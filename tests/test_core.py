"""Unit tests for the backend word-counting logic."""

from wordcounter.backend.core import (
    TextStats,
    WordCount,
    count_file,
    count_text,
    tokenize,
)


def test_tokenize_lowercases_and_strips_punctuation():
    assert tokenize("Hello, WORLD! Foo_bar baz") == [
        "hello",
        "world",
        "foo",
        "bar",
        "baz",
    ]


def test_normal_text_counts_lines_words_characters_and_top_words():
    text = "Hello world\nHello world\n"

    stats = count_text(text)

    assert stats.lines == 2
    assert stats.words == 4
    assert stats.characters == len(text)
    assert stats.top_n == 10
    assert stats.top_words == (
        WordCount(word="hello", count=2),
        WordCount(word="world", count=2),
    )


def test_empty_text_has_zero_counts_and_no_top_words():
    assert count_text("") == TextStats(
        lines=0,
        words=0,
        characters=0,
        top_n=10,
        top_words=(),
    )


def test_unicode_words_are_lowercased_and_counted():
    text = "Привет мир! Привет."

    stats = count_text(text)

    assert stats.lines == 1
    assert stats.words == 3
    assert stats.characters == len(text)
    assert stats.top_words == (
        WordCount(word="привет", count=2),
        WordCount(word="мир", count=1),
    )


def test_punctuation_only_text_has_no_words_but_one_line():
    text = "!!! ... ???"

    stats = count_text(text)

    assert stats.lines == 1
    assert stats.words == 0
    assert stats.characters == len(text)
    assert stats.top_words == ()


def test_ties_are_broken_by_lowercased_lexicographic_order():
    stats = count_text("b a b a c")

    assert stats.top_words == (
        WordCount(word="a", count=2),
        WordCount(word="b", count=2),
        WordCount(word="c", count=1),
    )


def test_top_n_limits_the_number_of_returned_words():
    stats = count_text("a b c d", top_n=2)

    assert stats.top_n == 2
    assert stats.top_words == (
        WordCount(word="a", count=1),
        WordCount(word="b", count=1),
    )


def test_top_n_zero_returns_no_words():
    stats = count_text("a b c", top_n=0)

    assert stats.top_n == 0
    assert stats.top_words == ()


def test_count_file_reads_utf8_file(tmp_path):
    path = tmp_path / "sample.txt"
    path.write_text("one two\none\n", encoding="utf-8")

    stats = count_file(path)

    assert stats.lines == 2
    assert stats.words == 3
    assert stats.characters == len("one two\none\n")
    assert stats.top_words == (
        WordCount(word="one", count=2),
        WordCount(word="two", count=1),
    )
