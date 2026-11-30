# py-word-counter-cli — Architecture

## 1. Overview

`py-word-counter-cli` is a minimal, dependency-free Python command-line utility.
It reads a UTF-8 text file and prints:

- total number of lines,
- total number of words,
- total number of characters,
- the 10 most frequent words with their occurrence counts.

The project deliberately has **no database and no network server**. The
"backend" is the pure word-counting domain logic; the "frontend" is the CLI
argument parsing, output formatting, and process exit-code handling.

## 2. Stack

| Concern    | Choice                                      |
| ---------- | ------------------------------------------- |
| Language   | Python 3.10+                                |
| Runtime deps | none (standard library only)              |
| CLI parsing | `argparse`                                 |
| Counting   | `collections.Counter`, `re`, `pathlib`      |
| Packaging  | `setuptools` via `pyproject.toml`           |
| Tests      | `pytest` (dev dependency only)              |

No third-party packages are required at runtime.

## 3. Directory structure

```text
.
├── ARCHITECTURE.md
├── README.md
├── pyproject.toml
├── examples/
│   └── sample.txt
├── src/
│   └── wordcounter/
│       ├── __init__.py          # public package exports
│       ├── __main__.py          # python -m wordcounter entry point
│       ├── backend/             # backend: pure domain/counting logic, no I/O
│       │   ├── __init__.py
│       │   └── core.py          # tokenization, counting, file reading
│       └── frontend/            # frontend: CLI/presentation layer
│           ├── __init__.py
│           └── cli.py           # argparse, formatting, exit codes
└── tests/
    └── test_core.py             # unit tests for core logic
```

### Backend/frontend responsibility split

- **Backend folder** (`src/wordcounter/backend/`): owns the domain rules.
  It knows how to tokenize text and compute counts. It never parses CLI
  arguments and never prints to stdout/stderr. It can be imported and unit
  tested directly.
- **Frontend folder** (`src/wordcounter/frontend/`): owns presentation and
  process concerns. It parses command-line arguments, reads the requested
  file through the backend, formats the result, prints it, and returns the
  correct process exit code.
- **`__main__.py`**: tiny entry point that delegates to the frontend so
  `python -m wordcounter` works.

## 4. Data model

### `WordCount`

```python
@dataclass(frozen=True)
class WordCount:
    word: str
    count: int
```

### `TextStats`

```python
@dataclass(frozen=True)
class TextStats:
    lines: int
    words: int
    characters: int
    top_n: int
    top_words: tuple[WordCount, ...]
```

- `lines`: number of lines, computed as `len(text.splitlines())`.
- `words`: number of tokens after applying the tokenization rule.
- `characters`: number of Unicode code points, computed as `len(text)`.
- `top_n`: requested number of top frequent words (default `10`).
- `top_words`: deterministic top words, shorter when the vocabulary is smaller.

## 5. Tokenization rule

A **word token** is a maximal sequence of Unicode alphanumeric characters.
The implementation uses the regex `[^\W_]+` with Unicode enabled:

- tokens are lowercased with `str.lower()`;
- punctuation, whitespace, symbols, and underscores are treated as separators;
- digits are considered alphanumeric (for example `python3` is one token);
- Unicode letters such as Cyrillic are supported.

Examples:

| Input                  | Tokens                        |
| ---------------------- | ----------------------------- |
| `Hello, WORLD!`        | `hello`, `world`              |
| `foo_bar baz`          | `foo`, `bar`, `baz`           |
| `Привет мир! Привет.`  | `привет`, `мир`, `привет`     |
| `!!! ... ???`          | *(no tokens)*                 |

## 6. Top-N selection and tie-breaking

Frequencies are ranked deterministically:

1. higher word count first;
2. if counts are equal, lexicographic ascending order by the lowercased word
   using Python's Unicode string ordering.

For example, `"b a b a c"` produces top words:

```text
a: 2
b: 2
c: 1
```

## 7. Encoding

- Input files are read as **UTF-8 by default**.
- CLI users can override with `--encoding NAME`, but UTF-8 is the documented
  default and the only required supported encoding.
- Character count is measured in Unicode code points, not bytes.

## 8. API contracts

### 8.1 Python core API (backend)

Importable from `wordcounter.backend.core` and re-exported by
`wordcounter`:

```python
from wordcounter import count_text, count_file, tokenize
from wordcounter.backend.core import TextStats, WordCount
```

#### `tokenize(text: str) -> list[str]`

Returns the lowercased token list.

```python
>>> tokenize("Hello, WORLD!")
['hello', 'world']
```

#### `count_text(text: str, top_n: int = 10) -> TextStats`

Counts a string already held in memory.

```python
>>> stats = count_text("Hello, hello world.")
>>> stats
TextStats(lines=1, words=3, characters=19, top_n=10,
           top_words=(WordCount(word='hello', count=2),
                      WordCount(word='world', count=1)))
```

#### `count_file(path: str | Path, encoding: str = "utf-8", top_n: int = 10) -> TextStats`

Reads a text file and returns the same `TextStats` data.

```python
>>> count_file("examples/sample.txt")
TextStats(lines=..., words=..., characters=..., top_n=10, top_words=...)
```

### 8.2 CLI contract (frontend)

```text
usage: wordcounter [-h] [--encoding ENCODING] [--top N] file
```

Request example:

```bash
python -m wordcounter examples/sample.txt
```

Response example (stdout):

```text
Lines: 3
Words: 21
Characters: 127
Top 10 words:
hello: 3
several: 2
words: 2
world: 2
a: 1
again: 1
and: 1
contains: 1
file: 1
is: 1
```

Exit codes:

| Code | Meaning                                    |
| ---- | ------------------------------------------ |
| 0    | success                                    |
| 1    | file/IO/encoding error (message on stderr) |
| 2    | command-line argument error (`argparse`)   |

## 9. Error handling

- Missing/unreadable file or invalid encoding: frontend catches `OSError`,
  `UnicodeError`, and `LookupError`, prints `error: <detail>` to stderr, and
  returns exit code `1`.
- Invalid CLI usage is handled by `argparse` with exit code `2`.
- Invalid `--top` value (non-integer or less than 1) is rejected during CLI
  parsing.

## 10. Run and test commands

From the project root:

```bash
# install the project in editable mode (once)
python3 -m pip install -e .

# run on the sample file
python -m wordcounter examples/sample.txt

# or use the console script
wordcounter examples/sample.txt

# install test dependency and run tests
python3 -m pip install -e '.[dev]'
pytest
# equivalent:
python -m pytest
```

For development without installing, `PYTHONPATH=src python -m wordcounter ...`
also works.
