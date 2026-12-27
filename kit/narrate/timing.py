"""Which sentence is heard when, so that a reader can light it up."""

from __future__ import annotations

import re

import numpy as np

from .chunking import _ends_with_abbreviation

# The end of a sentence with its closing quotes: before a space, or in scripts without spaces.
_END = re.compile(r"""[.!?…։؟۔።]["'”’»)\]]*\s+|[。！？।॥။]+[」』”’）】]*\s*""")
FRAME = 0.01  # Seconds.


def sentences(text: str) -> list[str]:
    """``text`` cut between sentences, in any language. Joined, the pieces give it back."""
    found, start = [], 0
    for end in _END.finditer(text):
        following = text[end.end():end.end() + 1]
        if not following:
            break
        # "Why now?" he said. And in Japanese: 「…。」と言った
        if following.islower() or end[0].rstrip()[-1:] in "」』" and following in "とっ":
            continue
        if _ends_with_abbreviation(text[start:end.end()]):
            continue
        found.append(text[start:end.end()])
        start = end.end()
    return found + [text[start:]] if text[start:] else found


def _pauses(samples: np.ndarray, rate: int) -> list[tuple[float, float]]:
    step = int(rate * FRAME)
    frames = samples[: samples.size // step * step].reshape(-1, step)
    if not len(frames):
        return []
    level = np.sqrt(np.mean(frames.astype(np.float64) ** 2, axis=1))
    loud = level[level > 0.1 * level.max()]
    quiet = np.concatenate([[False], level < 0.1 * (np.median(loud) if loud.size else 0), [False]])
    edges = np.flatnonzero(quiet[1:] != quiet[:-1]).reshape(-1, 2) * FRAME
    return [(a, b) for a, b in edges.tolist() if b - a >= 0.08]


def _effort(sentence: str) -> float:
    """How long it takes to say, in letters. A comma is a short rest."""
    return len(sentence) + 4 * len(re.findall(r"[,;:—–]", sentence)) + 6


def sentence_starts(samples: np.ndarray, spoken: list[str], rate: int) -> list[float]:
    """Seconds at which each sentence begins.

    The voice model does not say, so this looks for the pauses that fit best:
    long ones, about as far apart as the sentences between them are long.
    """
    length = samples.size / rate
    letters = sum(map(_effort, spoken))
    if len(spoken) < 2 or not length:
        return [0.0] * len(spoken)
    pace = length / letters
    expected, total = [], 0
    for sentence in spoken[:-1]:
        total += _effort(sentence)
        expected.append(total * pace)
    pauses = [p for p in _pauses(samples, rate) if p[0] > 0.15 and p[1] < length - 0.15]

    # best[place] = (cost, the starts so far), for each place the last sentence may begin.
    best: dict[float, tuple[float, list[float]]] = {0.0: (0.0, [0.0])}
    for number, sentence in enumerate(spoken[:-1]):
        wanted = _effort(sentence) * pace
        near = [p for p in pauses if abs(p[1] - expected[number]) < 4 + 0.15 * length]
        places = [(b, min(b - a, 0.8)) for a, b in near] + [(expected[number], -0.3)]
        step: dict[float, tuple[float, list[float]]] = {}
        for place, pause in places:
            options = [(cost + ((place - before - wanted) / (0.12 * wanted + 0.3)) ** 2 - 6 * pause, path)
                       for before, (cost, path) in best.items() if place > before]
            if options:
                cost, path = min(options, key=lambda o: o[0])
                step[place] = (cost, [*path, place])
        if not step:  # Nothing fits: the rest share what is left evenly.
            return [0.0, *expected]
        best = step
    last = _effort(spoken[-1]) * pace
    _, path = min((cost + ((length - place - last) / (0.12 * last + 0.3)) ** 2, path)
                  for place, (cost, path) in best.items())
    return [max(0.0, place - 0.04) for place in path]


def displayed_starts(shown: list[str], spoken: list[tuple[str, float]]) -> list[float]:
    """When each sentence as printed begins, given those that were spoken. They
    differ where "£3.50" is said as words or an over-long sentence was cut."""
    if not spoken:
        return []
    if len(shown) == len(spoken):
        return [start for _, start in spoken]
    places, total = [], 0
    for text, start in spoken:
        places.append((total, start))
        total += len(text)
    letters, done, found = sum(map(len, shown)) or 1, 0, []
    for text in shown:
        found.append(min(places, key=lambda p: abs(p[0] - done / letters * total))[1])
        done += len(text)
    return found
