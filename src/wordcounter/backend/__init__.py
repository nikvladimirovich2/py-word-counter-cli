"""Backend layer: pure word-counting domain logic.

This package contains no CLI parsing and no direct stdout/stderr writes.
"""

from wordcounter.backend.core import (
    TextStats,
    WordCount,
    count_file,
    count_text,
    tokenize,
)

__all__ = [
    "TextStats",
    "WordCount",
    "count_file",
    "count_text",
    "tokenize",
]
