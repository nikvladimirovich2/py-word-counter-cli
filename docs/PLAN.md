# py-word-counter-cli

A minimal Python console utility that reads a text file and reports line, word, character counts and the 10 most frequent words. It is implemented as a small module with separate CLI and core logic, unit tests, and README. No database or server components are included.

## Requirements
- Read a text file path provided as a command-line argument.
- Count and print total number of lines, words, and characters in the file.
- Print the 10 most frequent words with their occurrence counts.
- Expose the counting logic as importable Python functions in a separate module.
- Provide unit tests for core counting logic.
- Provide a short README with usage and testing instructions.

## Acceptance criteria
- Running `python -m wordcounter <file>` on a sample text file exits with code 0 and prints line, word, and character counts.
- The output includes exactly the top 10 most frequent words when at least 10 distinct words exist; fewer are shown for smaller vocabularies.
- Word counting is deterministic and documented: words are lowercased and punctuation is stripped before frequency analysis.
- Unit tests pass with `python -m pytest` or `pytest` and cover normal, empty, Unicode, punctuation-only, and tie cases.
- README contains installation/run/test commands and a short description of counting rules.
