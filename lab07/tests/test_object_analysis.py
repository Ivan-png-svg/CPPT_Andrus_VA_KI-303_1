"""Tests for polymorphic and structural analysis."""

from kzp_lab07.analysis import (
    analyze_books,
    filter_books,
    summarize_books,
    top_author,
    total_reading_time,
)
from kzp_lab07.models import AudioBook, PrintedBook


class ExternalReadable:
    """Independent class satisfying the Readable protocol."""

    @property
    def title(self):
        return "External record"

    @property
    def author(self):
        return "External author"

    def reading_time(self):
        return 75.0


def make_books():
    """Create a mixed library collection."""
    return [
        PrintedBook("A", "Author A", 2019, 100, "Novel"),
        PrintedBook("B", "Author A", 2020, 200, "Novel"),
        AudioBook("C", "Author B", 2024, 300, "Drama", 400),
    ]


def test_complete_statistics():
    statistics = analyze_books(make_books())

    assert statistics["count"] == 3
    assert statistics["total_pages"] == 600
    assert statistics["longest_book"].title == "C"
    assert statistics["genre_counts"] == {"Drama": 1, "Novel": 2}
    assert statistics["authors"] == {"Author A", "Author B"}


def test_filter_boundary():
    selected = filter_books(make_books(), 2020)

    assert len(selected) == 2
    assert [book.year for book in selected] == [2020, 2024]


def test_top_author():
    assert top_author(make_books()) == "Author A"


def test_top_author_tie():
    books = [
        PrintedBook("B", "Z", 2024, 100, "Novel"),
        PrintedBook("A", "A", 2024, 100, "Novel"),
    ]

    assert top_author(books) == "A"


def test_total_reading_time():
    assert total_reading_time(make_books()) == 550.0


def test_summary():
    summary = summarize_books(make_books())

    assert summary.count == 3
    assert summary.top_author == "Author A"
    assert summary.total_reading_time == 550.0


def test_structural_typing():
    external = ExternalReadable()

    summary = summarize_books([external])

    assert summary.count == 1
    assert summary.top_author == "External author"
    assert summary.total_reading_time == 75.0


def test_mixed_structural_typing():
    books = [*make_books(), ExternalReadable()]

    assert total_reading_time(books) == 625.0


def test_empty_statistics():
    statistics = analyze_books([])

    assert statistics["count"] == 0
    assert statistics["total_pages"] == 0
    assert statistics["longest_book"] is None
    assert statistics["genre_counts"] == {}
    assert statistics["authors"] == set()


def test_empty_summary():
    summary = summarize_books([])

    assert summary.count == 0
    assert summary.top_author is None
    assert summary.total_reading_time == 0.0


def test_generator_input():
    summary = summarize_books(book for book in make_books())

    assert summary.count == 3
    assert summary.total_reading_time == 550.0
