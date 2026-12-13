"""Tests for library data analysis."""

import pytest

from kzp_lab07.analysis import (
    analyze_books,
    count_by_genre,
    filter_books,
    longest_book,
    report_options,
    total_pages,
    unique_authors,
)
from kzp_lab07.models import PrintedBook


@pytest.fixture
def books():
    return [
        PrintedBook("Book A", "Author A", 2019, 100, "Novel"),
        PrintedBook("Book B", "Author A", 2020, 200, "Novel"),
        PrintedBook("Book C", "Author B", 2024, 300, "History"),
    ]


def test_default_filter(books):
    assert filter_books(books) == books[1:]


def test_custom_filter(books):
    assert filter_books(books, min_year=2024) == books[2:]


def test_boundary_year(books):
    assert books[1] in filter_books(books)
    assert books[0] not in filter_books(books)


def test_no_matching_books(books):
    assert filter_books(books, min_year=2030) == []


def test_genre_counts(books):
    assert count_by_genre(books) == {
        "History": 1,
        "Novel": 2,
    }


def test_unique_authors(books):
    assert unique_authors(books) == {
        "Author A",
        "Author B",
    }


def test_total_pages_args(books):
    assert total_pages(*books) == 600
    assert total_pages(*books[:2]) == 300
    assert total_pages() == 0


def test_default_report_options():
    assert report_options() == {
        "title": "Library analysis report",
        "variant": "1",
    }


def test_custom_report_options():
    assert report_options(
        title="Custom report",
        author="Andrus",
    ) == {
        "title": "Custom report",
        "variant": "1",
        "author": "Andrus",
    }


def test_longest_book(books):
    assert longest_book(books) == books[2]


def test_longest_book_tie(books):
    books[0].pages = 300
    assert longest_book(books) == books[0]
    assert longest_book(reversed(books)) == books[0]


def test_complete_analysis(books):
    result = analyze_books(books)

    assert result["count"] == 3
    assert result["total_pages"] == 600
    assert result["longest_book"] == books[2]
    assert result["genre_counts"] == {
        "History": 1,
        "Novel": 2,
    }
    assert result["authors"] == {
        "Author A",
        "Author B",
    }


def test_empty_analysis():
    assert analyze_books([]) == {
        "count": 0,
        "total_pages": 0,
        "longest_book": None,
        "genre_counts": {},
        "authors": set(),
    }


def test_generator_input(books):
    assert analyze_books(iter(books)) == analyze_books(books)
