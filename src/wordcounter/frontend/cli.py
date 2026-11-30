"""CLI frontend for the word counter.

This module owns argument parsing, output formatting, error reporting, and
process exit codes. It delegates all counting rules to the backend.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from wordcounter.backend.core import TextStats, count_file


def _positive_int(value: str) -> int:
    """Parse a command-line argument as an integer greater than zero."""
    try:
        parsed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid integer: {value!r}") from exc
    if parsed <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return parsed


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="wordcounter",
        description=(
            "Count lines, words, characters, and the most frequent words "
            "in a text file."
        ),
    )
    parser.add_argument("file", help="path to the input text file")
    parser.add_argument(
        "--encoding",
        default="utf-8",
        help="input file encoding (default: utf-8)",
    )
    parser.add_argument(
        "--top",
        type=_positive_int,
        default=10,
        help="number of top frequent words to print (default: 10)",
    )
    return parser


def format_stats(stats: TextStats) -> str:
    """Format aggregate counts as the CLI's stable text output."""
    lines = [
        f"Lines: {stats.lines}",
        f"Words: {stats.words}",
        f"Characters: {stats.characters}",
        f"Top {stats.top_n} words:",
    ]
    lines.extend(f"{item.word}: {item.count}" for item in stats.top_words)
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code.

    Args:
        argv: Command-line arguments, excluding the program name. Defaults to
            :data:`sys.argv[1:]`.

    Returns:
        0 on success, 1 on file/IO/encoding errors. Argument errors are
        handled by ``argparse`` and exit with code 2.
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        stats = count_file(
            path=args.file,
            encoding=args.encoding,
            top_n=args.top,
        )
    except (OSError, UnicodeError, LookupError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    sys.stdout.write(format_stats(stats))
    return 0
