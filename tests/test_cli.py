"""CLI integration tests for the word counter frontend."""

from wordcounter.frontend.cli import main


def test_cli_regular_file_prints_counts_and_exactly_top_ten(tmp_path, capsys):
    text = (
        "The quick brown fox jumps over the lazy dog.\n"
        "The fox and the dog play.\n"
    )
    path = tmp_path / "regular.txt"
    path.write_text(text, encoding="utf-8")

    exit_code = main([str(path)])

    assert exit_code == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    assert captured.out == (
        f"Lines: 2\n"
        f"Words: 15\n"
        f"Characters: {len(text)}\n"
        "Top 10 words:\n"
        "the: 4\n"
        "dog: 2\n"
        "fox: 2\n"
        "and: 1\n"
        "brown: 1\n"
        "jumps: 1\n"
        "lazy: 1\n"
        "over: 1\n"
        "play: 1\n"
        "quick: 1\n"
    )
    word_lines = captured.out.splitlines()[4:]
    assert len(word_lines) == 10


def test_cli_empty_file_prints_zero_counts(tmp_path, capsys):
    path = tmp_path / "empty.txt"
    path.write_text("", encoding="utf-8")

    exit_code = main([str(path)])

    assert exit_code == 0
    captured = capsys.readouterr()
    assert captured.out == "Lines: 0\nWords: 0\nCharacters: 0\nTop 10 words:\n"
    assert captured.err == ""


def test_cli_missing_file_returns_one_and_reports_error(tmp_path, capsys):
    missing = tmp_path / "does-not-exist.txt"

    exit_code = main([str(missing)])

    assert exit_code == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("error: ")
