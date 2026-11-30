# py-word-counter-cli

A minimal Python console utility that reads a text file and prints:

- total number of lines,
- total number of words,
- total number of characters,
- the 10 most frequent words with their occurrence counts.

The project has no database and no server. Runtime dependencies are standard
library only.

## Counting rules

- A word is a maximal sequence of Unicode alphanumeric characters.
- Words are lowercased before frequency analysis.
- Punctuation, whitespace, symbols, and underscores are separators.
- Lines are counted with Python's `str.splitlines()`.
- Characters are counted as Unicode code points.
- Top words are sorted by count descending, then alphabetically ascending
  for ties. Fewer than 10 words are shown when the vocabulary is smaller.

## Installation

### From the project source

```bash
python3 -m pip install -r requirements.txt
```

For development, also install the test dependency:

```bash
python3 -m pip install -r requirements.txt -r requirements-dev.txt
```

Or install in editable mode directly:

```bash
python3 -m pip install -e .
```

### With Docker

Build the image:

```bash
docker build -t py-word-counter-cli .
```

Run it with a text file mounted into the container:

```bash
docker run --rm -v "$PWD:/data" py-word-counter-cli /data/examples/sample.txt
```

With no arguments the image prints the CLI help:

```bash
docker run --rm py-word-counter-cli
```

## Usage

```bash
python -m wordcounter examples/sample.txt
```

or, after installation:

```bash
wordcounter examples/sample.txt
```

Example output:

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

Optional arguments:

```text
usage: wordcounter [-h] [--encoding ENCODING] [--top TOP] file
```

```bash
python -m wordcounter --encoding utf-8 --top 5 examples/sample.txt
```

Exit codes:

| Code | Meaning                                    |
| ---- | ------------------------------------------ |
| 0    | success                                    |
| 1    | file/IO/encoding error (message on stderr) |
| 2    | command-line argument error (`argparse`)   |

## API

The counting logic is importable from `wordcounter` (and from
`wordcounter.backend.core`):

```python
from wordcounter import count_text, count_file, tokenize
from wordcounter.backend.core import TextStats, WordCount

tokens = tokenize("Hello, WORLD!")
# ['hello', 'world']

stats = count_text("Hello, hello world.")
# TextStats(lines=1, words=3, characters=19, top_n=10,
#           top_words=(WordCount(word='hello', count=2),
#                      WordCount(word='world', count=1)))

file_stats = count_file("examples/sample.txt")
# TextStats(lines=3, words=21, characters=127, top_n=10, top_words=...)
```

### Public functions

- `tokenize(text: str) -> list[str]` — return lowercased word tokens.
- `count_text(text: str, top_n: int = 10) -> TextStats` — count a string.
- `count_file(path, encoding="utf-8", top_n=10) -> TextStats` — read and
  count a file.

### Data classes

- `WordCount(word: str, count: int)` — one word and its frequency.
- `TextStats(lines, words, characters, top_n, top_words)` — aggregate counts.

The backend layer (`src/wordcounter/backend/core.py`) contains no CLI or I/O
formatting logic; the frontend layer (`src/wordcounter/frontend/cli.py`)
owns argument parsing, output formatting, and exit codes. See
[`ARCHITECTURE.md`](ARCHITECTURE.md) for the full design notes.

## Testing

From the project root, in a clean virtual environment:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q
```

Or use the Makefile target:

```bash
make install-dev
make test
```

The CI workflow (`.github/workflows/ci.yml`) installs dependencies from the
same `requirements.txt` and `requirements-dev.txt` files and runs
`python -m pytest -q`.
