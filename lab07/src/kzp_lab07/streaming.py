"""Memory-efficient streaming analysis of library CSV files."""

from collections.abc import Iterable
from itertools import filterfalse
from pathlib import Path

from kzp_lab07.analysis import Statistics, longest_book
from kzp_lab07.loader import iter_books
from kzp_lab07.models import Book


def analyze_stream(
    books: Iterable[Book],
) -> Statistics:
    """Calculate statistics in a single pass."""
    count = 0
    pages = 0
    longest: Book | None = None
    genres: dict[str, int] = {}
    authors: set[str] = set()

    for book in books:
        count += 1
        pages += book.pages

        genre = book.genre
        genres[genre] = genres.get(genre, 0) + 1

        authors.add(book.author)

        if longest is None:
            longest = book
        else:
            longest = longest_book((longest, book))

    return Statistics(
        count=count,
        total_pages=pages,
        longest_book=longest,
        genre_counts=dict(sorted(genres.items())),
        authors=authors,
    )


def analyze_csv_stream(
    path: str | Path,
    min_year: int = 2020,
) -> Statistics:
    """Filter and analyze CSV records lazily."""
    selected = filterfalse(
        lambda book: book.year < min_year,
        iter_books(path),
    )

    return analyze_stream(selected)
