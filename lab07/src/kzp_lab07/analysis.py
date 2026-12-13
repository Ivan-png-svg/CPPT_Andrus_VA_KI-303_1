"""Analyze library objects for Lab 7, Variant 1."""

from collections import Counter
from collections.abc import Iterable
from typing import TypedDict

from kzp_lab07.models import Book, BookSummary, Readable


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
    return [book for book in books if book.year >= min_year]


def count_by_genre(
    books: Iterable[Book],
) -> dict[str, int]:
    """Count books in each genre."""
    counts = Counter(book.genre for book in books)
    return dict(sorted(counts.items()))


def unique_authors(
    books: Iterable[Book],
) -> set[str]:
    """Return unique book authors."""
    return {book.author for book in books}


def total_pages(*books: Book) -> int:
    """Calculate total pages using positional arguments."""
    return sum(book.pages for book in books)


def report_options(**kwargs: str) -> dict[str, str]:
    """Configure report metadata."""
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
            -book.pages,
            book.author,
            book.year,
            book.genre,
        ),
        default=None,
    )


def analyze_books(
    books: Iterable[Book],
) -> Statistics:
    """Calculate statistics compatible with Lab 6."""
    records = list(books)

    return Statistics(
        count=len(records),
        total_pages=total_pages(*records),
        longest_book=longest_book(records),
        genre_counts=count_by_genre(records),
        authors=unique_authors(records),
    )


def top_author(books: Iterable[Readable]) -> str | None:
    """Find the most frequent author."""
    counts = Counter(book.author for book in books)

    return min(
        counts,
        key=lambda author: (-counts[author], author),
        default=None,
    )


def total_reading_time(books: Iterable[Readable]) -> float:
    """Calculate reading time through the common protocol."""
    return sum(
        (book.reading_time() for book in books),
        0.0,
    )


def summarize_books(books: Iterable[Readable]) -> BookSummary:
    """Create an immutable summary without subtype checks."""
    records = list(books)

    return BookSummary(
        count=len(records),
        top_author=top_author(records),
        total_reading_time=total_reading_time(records),
    )
