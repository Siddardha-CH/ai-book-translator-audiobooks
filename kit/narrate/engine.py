"""The speech engine: a thin, testable wrapper around Kokoro ONNX.

Loading the model is slow (a few seconds) and memory-hungry (roughly 1 GB for
the fp32 graph), so an :class:`Engine` is created once and reused. Worker
processes each hold their own instance.
"""

from __future__ import annotations

import logging
import os
from functools import lru_cache
from pathlib import Path
from typing import Protocol

import numpy as np

from .config import SAMPLE_RATE, ModelVariant, Settings, cache_dir, parse_voice_blend
from .errors import NarrateError
from .models import ensure_models

log = logging.getLogger(__name__)


def _quieten_backends() -> None:
    """Silence the noisy third-party loggers.

    ``phonemizer`` warns about a word-count mismatch on essentially every call
    because espeak collapses some tokens; it is not actionable and would
    otherwise print once per chunk. Set ``NARRATE_DEBUG_BACKENDS=1`` to keep it.
    """
    if os.environ.get("NARRATE_DEBUG_BACKENDS"):
        return
    for name in ("phonemizer", "espeakng_loader"):
        logging.getLogger(name).setLevel(logging.ERROR)


_quieten_backends()


# espeak-ng keeps its data directory in a fixed-size buffer and, handed a
# longer path, silently falls back to the path it was *built* with -- which on
# a pip wheel is a CI runner's. The symptom is "Error processing file
# '/Users/runner/.../phontab'" and the process exiting. A checkout nested a
# few folders deep (a git worktree, say) is enough to cross it.
_ESPEAK_PATH_LIMIT = 150


def _espeak_config():
    """An EspeakConfig whose data path espeak will actually accept.

    None when the bundled path is short enough to use as-is; otherwise a copy
    of the data (about 20 MB, made once) in the short cache directory. A
    symlink is not enough: phonemizer resolves it back to the long path.
    """
    try:
        import espeakng_loader
        from kokoro_onnx.config import EspeakConfig
    except ImportError:  # pragma: no cover - dependency guard
        return None
    data = Path(espeakng_loader.get_data_path())
    if len(str(data)) <= _ESPEAK_PATH_LIMIT:
        return None
    copy = cache_dir() / "espeak-ng-data"
    if len(str(copy)) > _ESPEAK_PATH_LIMIT:  # pragma: no cover
        raise NarrateError(
            f"espeak-ng cannot use a data path this long: {copy}. "
            "Set NARRATE_HOME to a shorter directory."
        )
    # phontab is the file espeak reads first; its size changing is the cheap
    # tell that the wheel was upgraded and the copy is stale.
    stale = not (copy / "phontab").is_file() or (
        (copy / "phontab").stat().st_size != (data / "phontab").stat().st_size
    )
    if stale:
        import shutil

        shutil.rmtree(copy, ignore_errors=True)
        shutil.copytree(data, copy)
    return EspeakConfig(data_path=str(copy))


class SpeechEngine(Protocol):
    """The surface the pipeline depends on, so tests can substitute a fake."""

    sample_rate: int

    def synthesise(self, text: str, *, voice: str, speed: float, language: str) -> np.ndarray: ...

    def count_tokens(self, text: str, *, language: str) -> int: ...

    def voices(self) -> list[str]: ...


class KokoroEngine:
    """Speech synthesis backed by the Kokoro-82M ONNX model.

    Args:
        model: Path to the ``.onnx`` graph.
        voices: Path to the voice embedding blob.
        threads: ONNX intra-op threads. 0 leaves the runtime default. Use 1
            when running several worker processes on a small machine.
    """

    sample_rate = SAMPLE_RATE

    def __init__(self, model: Path, voices: Path, *, threads: int = 0) -> None:
        if threads:
            # Must be set before onnxruntime creates its thread pools.
            os.environ.setdefault("OMP_NUM_THREADS", str(threads))
        try:
            from kokoro_onnx import Kokoro
        except ImportError as exc:  # pragma: no cover - dependency guard
            raise NarrateError(
                "kokoro-onnx is not installed. Run `pip install kokoro-onnx`."
            ) from exc

        self._model_path = Path(model)
        self._voices_path = Path(voices)
        self._kokoro = Kokoro(
            str(self._model_path), str(self._voices_path), espeak_config=_espeak_config()
        )
        self._tokenizer = None

    # --- construction helpers ------------------------------------------------
    @classmethod
    def from_settings(cls, settings: Settings, *, threads: int = 0) -> KokoroEngine:
        paths = ensure_models(settings.variant, settings.model_dir, download=False)
        return cls(paths.model, paths.voices, threads=threads)

    @classmethod
    def load(
        cls,
        variant: ModelVariant = "fp32",
        directory: Path | None = None,
        *,
        download: bool = True,
        threads: int = 0,
    ) -> KokoroEngine:
        paths = ensure_models(variant, directory, download=download)
        return cls(paths.model, paths.voices, threads=threads)

    # --- synthesis -----------------------------------------------------------
    def synthesise(
        self, text: str, *, voice: str, speed: float = 1.0, language: str = "en-us"
    ) -> np.ndarray:
        """Render one chunk of text to mono float32 audio at 24 kHz.

        Empty or punctuation-only input returns an empty array rather than
        raising, so callers can chunk freely.
        """
        if not text or not text.strip():
            return np.zeros(0, dtype=np.float32)
        style = self._voice_style(voice)
        samples, rate = self._kokoro.create(text, voice=style, speed=speed, lang=language)
        if rate != self.sample_rate:  # pragma: no cover - model is fixed at 24 kHz
            raise NarrateError(f"unexpected sample rate {rate} from the model")
        return np.asarray(samples, dtype=np.float32)

    def _voice_style(self, voice: str):
        """Resolve a voice id or blend into something Kokoro accepts."""
        pairs = parse_voice_blend(voice)
        if len(pairs) == 1:
            return pairs[0][0]
        blended = None
        for name, weight in pairs:
            style = np.asarray(self._kokoro.get_voice_style(name), dtype=np.float32)
            blended = style * weight if blended is None else blended + style * weight
        return blended

    # --- text measurement ----------------------------------------------------
    def count_tokens(self, text: str, *, language: str = "en-us") -> int:
        """Phonemes in ``text``, used to keep chunks under the limit.

        Counted before tokenising: kokoro-onnx 0.7 refuses to tokenise anything
        over the limit, and over-long text is just what needs measuring.
        """
        tokenizer = self._get_tokenizer()
        if tokenizer is None:  # pragma: no cover - older kokoro-onnx
            from .chunking import CHARS_PER_TOKEN

            return int(len(text) / CHARS_PER_TOKEN) + 1
        return len(tokenizer.phonemize(text, lang=language))

    def phonemes(self, text: str, *, language: str = "en-us") -> str:
        """The IPA the model will actually speak. Useful for checking a name."""
        tokenizer = self._get_tokenizer()
        if tokenizer is None:  # pragma: no cover
            raise NarrateError("this kokoro-onnx build does not expose a tokenizer")
        return tokenizer.phonemize(text, lang=language)

    def _get_tokenizer(self):
        if self._tokenizer is None:
            try:
                # The model's own tokenizer when it has one: it is already
                # pointed at the right espeak data, and a second instance
                # would initialise espeak again.
                tokenizer = getattr(self._kokoro, "tokenizer", None)
                if tokenizer is None:
                    from kokoro_onnx.tokenizer import Tokenizer

                    tokenizer = Tokenizer(_espeak_config())
                self._tokenizer = tokenizer
            except Exception as exc:  # pragma: no cover - optional path
                log.debug("tokenizer unavailable: %s", exc)
                self._tokenizer = False
        return self._tokenizer or None

    # --- introspection -------------------------------------------------------
    def voices(self) -> list[str]:
        """Every voice id in the loaded voice pack, sorted."""
        return sorted(self._kokoro.get_voices())

    def providers(self) -> list[str]:
        """The onnxruntime providers the model runs on, fastest first."""
        return list(self._kokoro.sess.get_providers())

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"KokoroEngine(model={self._model_path.name!r})"


@lru_cache(maxsize=2)
def _cached_engine(model: str, voices: str, threads: int) -> KokoroEngine:
    return KokoroEngine(Path(model), Path(voices), threads=threads)


def get_engine(settings: Settings, *, threads: int = 0, download: bool = True) -> KokoroEngine:
    """Load (or reuse) an engine for ``settings``.

    Repeated calls with the same model return the same instance, which matters
    because loading costs several seconds and about a gigabyte.
    """
    paths = ensure_models(settings.variant, settings.model_dir, download=download)
    return _cached_engine(str(paths.model), str(paths.voices), threads)


def available_voices(settings: Settings | None = None) -> list[str]:
    """List voice ids, loading the model if it is not already in memory."""
    return get_engine(settings or Settings()).voices()
