"""Analyze library records for variant 1."""

from collections.abc import Iterable
from typing import TypedDict

from kzp_lab06.loader import Book


class Statistics(TypedDict):
    """Represent calculated library statistics."""

    count: int
    total_pages: int
    longest_book: Book | None
    genre_counts: dict[str, int]
    authors: set[str]


def filter_books(
    books: Iterable[Book],
    min_year: int = 2020,
) -> list[Book]:
    """Select books published from the specified year."""
    return [book for book in books if book["year"] >= min_year]


def count_by_genre(
    books: Iterable[Book],
) -> dict[str, int]:
    """Count books in each genre."""
    counts: dict[str, int] = {}

    for book in books:
        genre = book["genre"]
        counts[genre] = counts.get(genre, 0) + 1

    return dict(sorted(counts.items()))


def unique_authors(
    books: Iterable[Book],
) -> set[str]:
    """Return unique book authors."""
    return {book["author"] for book in books}


def total_pages(*books: Book) -> int:
    """Calculate the total pages using positional arguments."""
    return sum(book["pages"] for book in books)


def report_options(**kwargs: str) -> dict[str, str]:
    """Configure report metadata using keyword arguments."""
    options = {
        "title": "Library analysis report",
        "variant": "1",
    }

    options.update(kwargs)
    return options


def longest_book(
    books: Iterable[Book],
) -> Book | None:
    """Find the longest book with deterministic tie handling."""
    return min(
        books,
        key=lambda book: (
            -book["pages"],
            book["title"],
            book["author"],
            book["year"],
            book["genre"],
        ),
        default=None,
    )


def analyze_books(
    books: Iterable[Book],
) -> Statistics:
    """Calculate complete statistics for a collection of books."""
    records = list(books)

    return Statistics(
        count=len(records),
        total_pages=total_pages(*records),
        longest_book=longest_book(records),
        genre_counts=count_by_genre(records),
        authors=unique_authors(records),
    )
