"""Audio assembly: timelines, loudness, and encoding.

Synthesis produces many short fragments. This module joins them with musical
pauses, keeps track of where each chapter starts, normalises the result to
audiobook loudness, and hands it to ffmpeg for encoding with chapter markers.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import soundfile as sf

from .config import SAMPLE_RATE, Loudness, OutputFormat
from .errors import EncodingError, FFmpegNotFoundError

__all__ = ["Timeline", "ChapterMark", "find_ffmpeg", "encode", "write_wav", "peak_dbfs"]


@dataclass(frozen=True)
class ChapterMark:
    """A chapter boundary, in seconds."""

    title: str
    start: float
    end: float

    @property
    def duration(self) -> float:
        return self.end - self.start


@dataclass
class Timeline:
    """An append-only buffer of audio with chapter bookkeeping.

    Everything is mono float32 at :data:`narrate.config.SAMPLE_RATE`.
    """

    sample_rate: int = SAMPLE_RATE
    _pieces: list[np.ndarray] = field(default_factory=list, repr=False)
    _marks: list[ChapterMark] = field(default_factory=list, repr=False)
    _samples: int = 0
    _open_chapter: tuple[str, int] | None = None

    # --- writing -------------------------------------------------------------
    def add_audio(self, samples: np.ndarray) -> None:
        if samples.size == 0:
            return
        if samples.ndim != 1:
            samples = samples.reshape(-1)
        self._pieces.append(np.asarray(samples, dtype=np.float32))
        self._samples += samples.size

    def add_silence(self, seconds: float) -> None:
        count = int(round(max(0.0, seconds) * self.sample_rate))
        if count:
            self._pieces.append(np.zeros(count, dtype=np.float32))
            self._samples += count

    def start_chapter(self, title: str) -> None:
        """Close any open chapter and begin a new one at the current position."""
        self.end_chapter()
        self._open_chapter = (title, self._samples)

    def end_chapter(self) -> None:
        if self._open_chapter is None:
            return
        title, start = self._open_chapter
        self._marks.append(
            ChapterMark(title, start / self.sample_rate, self._samples / self.sample_rate)
        )
        self._open_chapter = None

    # --- reading -------------------------------------------------------------
    @property
    def duration(self) -> float:
        return self._samples / self.sample_rate

    def chapters(self) -> list[ChapterMark]:
        self.end_chapter()
        return list(self._marks)

    def to_array(self) -> np.ndarray:
        if not self._pieces:
            return np.zeros(0, dtype=np.float32)
        return np.concatenate(self._pieces)

    def write(self, path: Path) -> Path:
        return write_wav(path, self.to_array(), self.sample_rate)


def write_wav(path: Path, samples: np.ndarray, sample_rate: int = SAMPLE_RATE) -> Path:
    """Write mono audio to a 16-bit WAV, creating parent directories."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(samples))) if samples.size else 0.0
    if peak > 1.0:
        # Kokoro can exceed full scale on plosives; scale rather than clip.
        samples = samples / peak
    # Written aside then renamed, so a killed run never leaves half a chapter
    # for the next one to mistake for a finished one.
    partial = path.with_name(path.name + ".part")
    sf.write(str(partial), samples, sample_rate, format="WAV", subtype="PCM_16")
    with partial.open("rb+") as written:
        os.fsync(written.fileno())  # Or a power cut could leave the name without the sound.
    partial.replace(path)
    return path


def is_whole(path: Path) -> bool:
    """Whether a WAV written by :func:`write_wav` is all there."""
    try:
        with path.open("rb") as handle:
            head = handle.read(44)
        return (head[:4] == b"RIFF" and head[36:40] == b"data"
                and 44 + int.from_bytes(head[40:44], "little") == path.stat().st_size)
    except OSError:
        return False


def read_wav(path: Path) -> tuple[np.ndarray, int]:
    samples, rate = sf.read(str(path), dtype="float32")
    if samples.ndim > 1:
        samples = samples.mean(axis=1)
    return samples, rate


def peak_dbfs(samples: np.ndarray) -> float:
    """Peak level in dBFS, or -inf for silence."""
    if samples.size == 0:
        return float("-inf")
    peak = float(np.max(np.abs(samples)))
    return 20 * float(np.log10(peak)) if peak > 0 else float("-inf")


def clipped_runs(samples: np.ndarray, threshold: float = 0.999, min_run: int = 3) -> int:
    """Count runs of consecutive samples pinned at full scale.

    Isolated peaks are normal; runs are audible distortion.
    """
    if samples.size == 0:
        return 0
    pinned = np.abs(samples) >= threshold
    if not pinned.any():
        return 0
    edges = np.diff(pinned.astype(np.int8))
    starts = list(np.flatnonzero(edges == 1) + 1)
    ends = list(np.flatnonzero(edges == -1) + 1)
    if pinned[0]:
        starts.insert(0, 0)
    if pinned[-1]:
        ends.append(pinned.size)
    return sum(1 for s, e in zip(starts, ends, strict=True) if e - s >= min_run)


# --- ffmpeg ------------------------------------------------------------------

_WINDOWS_HINTS = (
    r"C:\ffmpeg\bin\ffmpeg.exe",
    r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
)


def find_ffmpeg(name: str = "ffmpeg") -> str:
    """Locate ffmpeg (or ffprobe), with a helpful error if it is absent."""
    found = shutil.which(name)
    if found:
        return found
    if sys.platform == "win32":
        for hint in _WINDOWS_HINTS:
            candidate = Path(hint if name == "ffmpeg" else hint.replace("ffmpeg", name))
            if candidate.is_file():
                return str(candidate)
    raise FFmpegNotFoundError(
        f"{name} was not found on PATH. Install it with "
        "`winget install Gyan.FFmpeg` on Windows, `brew install ffmpeg` on macOS, "
        "or `sudo apt install ffmpeg` on Debian/Ubuntu. "
        "WAV output works without it."
    )


def _run(command: Sequence[str]) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        tail = "\n".join(result.stderr.strip().splitlines()[-8:])
        raise EncodingError(f"{Path(command[0]).name} failed:\n{tail}")
    return result


def measure_loudness(source: Path, target: Loudness) -> dict[str, str]:
    """First loudnorm pass: measure the input."""
    ffmpeg = find_ffmpeg()
    result = subprocess.run(
        [
            ffmpeg,
            "-hide_banner",
            "-nostats",
            "-i",
            str(source),
            "-af",
            f"loudnorm=I={target.integrated_lufs}:TP={target.true_peak_db}"
            f":LRA={target.range_lu}:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True, encoding="utf-8", errors="replace",
    )
    try:
        blob = result.stderr[result.stderr.rindex("{") : result.stderr.rindex("}") + 1]
        return json.loads(blob)
    except (ValueError, json.JSONDecodeError) as exc:
        raise EncodingError("could not measure loudness; is the audio empty?") from exc


def _loudnorm_filter(target: Loudness, measured: dict[str, str]) -> str:
    return (
        f"loudnorm=I={target.integrated_lufs}:TP={target.true_peak_db}:LRA={target.range_lu}"
        f":measured_I={measured['input_i']}:measured_TP={measured['input_tp']}"
        f":measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}"
        f":offset={measured['target_offset']}:linear=true:print_format=summary"
    )


def build_metadata(
    chapters: Iterable[ChapterMark],
    *,
    title: str | None = None,
    artist: str | None = None,
    album: str | None = None,
    comment: str | None = None,
) -> str:
    """Build an ffmetadata document with tags and chapter markers."""
    lines = [";FFMETADATA1"]
    for key, value in (
        ("title", title),
        ("artist", artist),
        ("album", album),
        ("comment", comment),
    ):
        if value:
            lines.append(f"{key}={_escape_metadata(value)}")
    for mark in chapters:
        lines += [
            "[CHAPTER]",
            "TIMEBASE=1/1000",
            f"START={int(mark.start * 1000)}",
            f"END={int(mark.end * 1000)}",
            f"title={_escape_metadata(mark.title)}",
        ]
    return "\n".join(lines) + "\n"


def _escape_metadata(value: str) -> str:
    for char in ("\\", "=", ";", "#", "\n"):
        value = value.replace(char, "\\" + char if char != "\n" else " ")
    return value


_CODECS: dict[OutputFormat, list[str]] = {
    "mp3": ["-codec:a", "libmp3lame", "-id3v2_version", "3", "-write_xing", "1"],
    "m4b": ["-codec:a", "aac", "-movflags", "+faststart"],
    "flac": ["-codec:a", "flac"],
    "wav": ["-codec:a", "pcm_s16le"],
}


def encode(
    source: Path,
    destination: Path,
    *,
    output_format: OutputFormat = "mp3",
    bitrate: str = "64k",
    sample_rate: int = 44_100,
    loudness: Loudness | None = None,
    chapters: Sequence[ChapterMark] = (),
    title: str | None = None,
    artist: str | None = None,
    album: str | None = None,
    comment: str | None = None,
) -> Path:
    """Encode a WAV into the final deliverable.

    Applies two-pass loudness normalisation when ``loudness`` is enabled, and
    embeds chapter markers when ``chapters`` is non-empty.
    """
    ffmpeg = find_ffmpeg()
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)

    command = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(source)]

    metadata_path: Path | None = None
    if chapters or title or artist or album or comment:
        metadata_path = source.with_suffix(".tags.tmp")
        metadata_path.write_text(
            build_metadata(chapters, title=title, artist=artist, album=album, comment=comment),
            encoding="utf-8",
        )
        command += ["-f", "ffmetadata", "-i", str(metadata_path), "-map_metadata", "1"]

    partial = destination.with_name(f"{destination.stem}.part{destination.suffix}")  # Whole files only.
    try:
        if loudness and loudness.enabled:
            command += ["-af", _loudnorm_filter(loudness, measure_loudness(source, loudness))]

        command += ["-ar", str(sample_rate), "-ac", "1"]
        command += _CODECS[output_format]
        if output_format in {"mp3", "m4b"}:
            command += ["-b:a", bitrate]
        command.append(str(partial))
        _run(command)
        partial.replace(destination)
    finally:
        partial.unlink(missing_ok=True)
        if metadata_path is not None:
            metadata_path.unlink(missing_ok=True)
    return destination


def probe_duration(path: Path) -> float:
    """Duration of a media file in seconds, via ffprobe."""
    ffprobe = find_ffmpeg("ffprobe")
    result = _run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "csv=p=0",
            str(path),
        ]
    )
    return float(result.stdout.strip())
