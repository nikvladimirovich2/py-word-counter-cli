"""py-word-counter-cli package.

The package is split into two layers:

* ``wordcounter.backend``: pure word-counting domain logic.
* ``wordcounter.frontend``: CLI argument parsing and output formatting.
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

__version__ = "0.1.0"
