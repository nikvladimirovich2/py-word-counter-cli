"""Core word-counting domain logic.

This module is the backend of the project. It is intentionally free of CLI
concerns so it can be imported and unit tested in isolation.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

_WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)


@dataclass(frozen=True)
class WordCount:
    """A single word and how many times it occurred."""

    word: str
    count: int


@dataclass(frozen=True)
class TextStats:
    """Aggregate counts for a text."""

    lines: int
    words: int
    characters: int
    top_n: int
    top_words: tuple[WordCount, ...]


def tokenize(text: str) -> list[str]:
    """Return lowercased word tokens from *text*.

    A token is a maximal sequence of Unicode alphanumeric characters.
    Whitespace, punctuation, symbols, and underscores act as separators.
    """
    return _WORD_RE.findall(text.lower())


def count_text(text: str, top_n: int = 10) -> TextStats:
    """Count lines, words, characters, and the top *top_n* frequent words.

    Args:
        text: The input text.
        top_n: Maximum number of frequent words to return. Must be >= 0.

    Returns:
        A :class:`TextStats` object. Top words are sorted by count descending
        and then by word ascending for deterministic tie-breaking.
    """
    if top_n < 0:
        raise ValueError("top_n must be >= 0")

    tokens = tokenize(text)
    frequencies = Counter(tokens)
    ranked = sorted(frequencies.items(), key=lambda item: (-item[1], item[0]))
    top_words = tuple(
        WordCount(word=word, count=count) for word, count in ranked[:top_n]
    )

    return TextStats(
        lines=len(text.splitlines()),
        words=len(tokens),
        characters=len(text),
        top_n=top_n,
        top_words=top_words,
    )


def count_file(
    path: str | Path,
    encoding: str = "utf-8",
    top_n: int = 10,
) -> TextStats:
    """Read *path* as a text file and count its contents.

    Args:
        path: Filesystem path to the input file.
        encoding: Text encoding to use when reading the file.
        top_n: Maximum number of frequent words to return.

    Returns:
        A :class:`TextStats` object.
    """
    text = Path(path).read_text(encoding=encoding)
    return count_text(text=text, top_n=top_n)
