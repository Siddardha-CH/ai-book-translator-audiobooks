"""Pronunciation overrides.

Neural TTS front-ends get most words right and a handful memorably wrong.
A lexicon maps a written form to a respelling that the phonemiser handles
correctly -- ``kimchi`` becomes ``kimchee`` because espeak otherwise says
"kim-chai".

Entries are matched on whole words, case-insensitively, and the replacement
inherits the capitalisation style of the text it replaces.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path


@dataclass(frozen=True)
class Lexicon:
    """An ordered collection of whole-word pronunciation substitutions."""

    entries: Mapping[str, str]

    # Derived at construction. Excluded from comparison and repr so two
    # lexicons with the same entries stay equal.
    _regex: re.Pattern[str] | None = field(init=False, repr=False, compare=False, default=None)
    _lookup: dict[str, str] = field(init=False, repr=False, compare=False, default_factory=dict)
    _cased_keys: frozenset[str] = field(init=False, repr=False, compare=False, default=frozenset())

    def __post_init__(self) -> None:
        # Longest first so "magnesium L-threonate" wins over "L-threonate".
        terms = sorted(self.entries, key=len, reverse=True)
        regex = None
        if terms:
            pattern = "|".join(re.escape(t) for t in terms)
            # \b does not anchor terms that start or end with punctuation, so
            # use look-arounds on word characters instead.
            regex = re.compile(rf"(?<!\w)(?:{pattern})(?!\w)", re.IGNORECASE)
        object.__setattr__(self, "_regex", regex)
        object.__setattr__(self, "_lookup", {k.lower(): v for k, v in self.entries.items()})
        object.__setattr__(
            self,
            "_cased_keys",
            frozenset(k.lower() for k in self.entries if k != k.lower()),
        )

    def apply(self, text: str) -> str:
        """Replace every known term in ``text`` with its respelling."""
        if self._regex is None:
            return text

        def substitute(match: re.Match[str]) -> str:
            original = match.group(0)
            key = original.lower()
            replacement = self._lookup[key]
            # A key written with capitals ("L-threonate", "PostgreSQL") is
            # already in its canonical form, so its replacement is used
            # verbatim. Only all-lowercase keys borrow the matched casing.
            if key in self._cased_keys:
                return replacement
            return _match_case(original, replacement)

        return self._regex.sub(substitute, text)

    def merged_with(self, other: Lexicon | Mapping[str, str]) -> Lexicon:
        """Return a new lexicon where ``other`` takes precedence."""
        extra = other.entries if isinstance(other, Lexicon) else other
        return Lexicon({**self.entries, **extra})

    def __len__(self) -> int:
        return len(self.entries)

    @classmethod
    def from_file(cls, path: str | Path) -> Lexicon:
        """Load a JSON object of ``{"written": "respelling"}`` pairs."""
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"{path}: expected a JSON object of term -> respelling")
        bad = [k for k, v in data.items() if not isinstance(v, str)]
        if bad:
            raise ValueError(f"{path}: non-string replacement for {bad[:3]}")
        return cls(data)

    @classmethod
    def empty(cls) -> Lexicon:
        return cls({})


def _match_case(original: str, replacement: str) -> str:
    """Carry the capitalisation of ``original`` over to ``replacement``.

    Only used for all-lowercase lexicon keys; a key that carries capitals is
    taken to be canonical and its replacement is left alone.
    """
    if original.isupper() and len(original) > 1:
        return replacement.upper()
    if original[:1].isupper():
        return replacement[:1].upper() + replacement[1:]
    return replacement


def default_lexicon() -> Lexicon:
    """The lexicon shipped with the package."""
    with resources.files(f"{__package__}.data").joinpath("lexicon.json").open(encoding="utf-8") as handle:
        return Lexicon(json.load(handle))


def build_lexicon(paths: Iterable[str | Path] = (), *, include_default: bool = True) -> Lexicon:
    """Combine the bundled lexicon with user files, later files winning."""
    lex = default_lexicon() if include_default else Lexicon.empty()
    for path in paths:
        lex = lex.merged_with(Lexicon.from_file(path))
    return lex
