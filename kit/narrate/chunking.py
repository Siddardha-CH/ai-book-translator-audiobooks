"""Split text into pieces the model can synthesise in one pass.

Kokoro accepts at most 510 phoneme tokens per call and silently truncates
anything longer, which is the easiest way to lose a sentence without noticing.
Chunks are therefore bounded by a real token count when a phonemiser is
available, and by a conservative character estimate when it is not.

Splitting happens at the most natural boundary available: sentence ends first,
then clause punctuation, then conjunctions, then whitespace.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable

__all__ = ["split_sentences", "chunk_text", "CHARS_PER_TOKEN"]

CHARS_PER_TOKEN = 3.3
"""Rough characters-per-phoneme-token ratio for English prose.

Measured over a book-length English corpus; used only when no token counter is
supplied, and deliberately pessimistic.
"""

# Abbreviations that end in a period without ending a sentence.
_NON_TERMINAL = {
    "mr",
    "mrs",
    "ms",
    "dr",
    "prof",
    "st",
    "vs",
    "etc",
    "e.g",
    "i.e",
    "fig",
    "no",
    "approx",
    "inc",
    "ltd",
    "jr",
    "sr",
    "al",
}

_SENTENCE_END = re.compile(r"(?<=[.!?])[\"')\]]*\s+")

# Preferred split points inside an over-long sentence, best first.
_SOFT_BREAKS: tuple[str, ...] = (
    "; ",
    ": ",
    ", ",
    " -- ",
    " and ",
    " but ",
    " or ",
    " which ",
    " that ",
    " because ",
    " so ",
    " ",
)


def _ends_with_abbreviation(text: str) -> bool:
    tail = text.rstrip()
    if not tail.endswith("."):
        return False
    word = re.split(r"[\s(]", tail)[-1].rstrip(".").lower()
    return word in _NON_TERMINAL or (len(word) == 1 and word.isalpha())


def split_sentences(text: str) -> list[str]:
    """Split prose into sentences, tolerating common abbreviations."""
    text = text.strip()
    if not text:
        return []
    pieces = _SENTENCE_END.split(text)
    sentences: list[str] = []
    for piece in pieces:
        piece = piece.strip()
        if not piece:
            continue
        if sentences and _ends_with_abbreviation(sentences[-1]):
            sentences[-1] = f"{sentences[-1]} {piece}"
        else:
            sentences.append(piece)
    return sentences


def _hard_split(text: str, budget: int, measure: Callable[[str], int]) -> list[str]:
    """Split one over-long sentence into pieces that each fit the budget."""
    out: list[str] = []
    remaining = text.strip()

    while remaining and measure(remaining) > budget:
        # Aim at the character position that corresponds to the budget, then
        # look for the nicest break at or before it.
        ratio = budget / max(measure(remaining), 1)
        target = max(20, int(len(remaining) * ratio))
        cut = -1
        for separator in _SOFT_BREAKS:
            found = remaining.rfind(separator, 20, target)
            if found > 0:
                cut = found + len(separator)
                break
        if cut <= 0:
            # No pleasant break: fall back to the hard target, then to a
            # forward search so we always make progress.
            cut = remaining.find(" ", target)
            cut = cut + 1 if cut > 0 else target
        head, remaining = remaining[:cut].strip(), remaining[cut:].strip()
        if not head:
            break
        out.append(head)

    if remaining:
        out.append(remaining)
    return out


def chunk_text(
    text: str,
    *,
    max_tokens: int = 400,
    measure: Callable[[str], int] | None = None,
    merge: bool = True,
) -> list[str]:
    """Break ``text`` into synthesis-sized chunks.

    Args:
        text: One block of normalised prose.
        max_tokens: Token budget per chunk. Kokoro's hard limit is 510.
        measure: Returns the token count of a string. Defaults to a character
            estimate, which needs no phonemiser and never underestimates.
        merge: Combine consecutive short sentences up to the budget. This gives
            noticeably more natural prosody than one sentence per call.

    Returns:
        Chunks in order, each within the budget. Never returns empty strings.
    """
    if max_tokens <= 0:
        raise ValueError("max_tokens must be positive")

    counter = measure or (lambda s: int(len(s) / CHARS_PER_TOKEN) + 1)

    chunks: list[str] = []
    for sentence in split_sentences(text):
        if counter(sentence) <= max_tokens:
            chunks.append(sentence)
        else:
            chunks.extend(_hard_split(sentence, max_tokens, counter))

    if not merge:
        return [c for c in chunks if c.strip()]

    merged: list[str] = []
    for chunk in chunks:
        if not chunk.strip():
            continue
        if merged:
            candidate = f"{merged[-1]} {chunk}"
            if counter(candidate) <= max_tokens:
                merged[-1] = candidate
                continue
        merged.append(chunk)
    return merged


def chunk_blocks(
    texts: Iterable[str],
    *,
    max_tokens: int = 400,
    measure: Callable[[str], int] | None = None,
) -> list[list[str]]:
    """Chunk several blocks, keeping the grouping so pauses can be inserted."""
    return [chunk_text(t, max_tokens=max_tokens, measure=measure) for t in texts]
