"""Generate deterministic library analysis reports."""

from pathlib import Path

from kzp_lab07.analysis import (
    Statistics,
    analyze_books,
    filter_books,
    report_options,
    summarize_books,
)
from kzp_lab07.errors import DataError
from kzp_lab07.models import Book
from kzp_lab07.resources import ManagedTextFile


def format_statistics(
    heading: str,
    statistics: Statistics,
) -> list[str]:
    """Format calculated statistics as report lines."""
    lines = [
        heading,
        "-" * 50,
        f"Book count: {statistics['count']}",
        f"Total pages: {statistics['total_pages']}",
        f"Unique authors: {len(statistics['authors'])}",
    ]

    longest = statistics["longest_book"]

    if longest is None:
        lines.append("Longest book: N/A")
    else:
        lines.append(f"Longest book: {longest.title} ({longest.pages} pages)")

    lines.extend(["", "Books by genre:"])

    if statistics["genre_counts"]:
        for genre, count in sorted(statistics["genre_counts"].items()):
            lines.append(f"  {genre}: {count}")
    else:
        lines.append("  No data")

    lines.extend(["", "Authors:"])

    if statistics["authors"]:
        lines.extend(f"  {author}" for author in sorted(statistics["authors"]))
    else:
        lines.append("  No data")

    return lines


def generate_report(
    books: list[Book],
    min_year: int = 2020,
    *additional_books: Book,
    **kwargs: str,
) -> str:
    """Generate a report compatible with Lab 6."""
    books = [*books, *additional_books]
    options = report_options(**kwargs)
    selected = filter_books(books, min_year)

    lines = [
        options["title"],
        f"Variant: {options['variant']}",
        f"Filter: year >= {min_year}",
        "=" * 50,
        "",
    ]

    for key, value in sorted(options.items()):
        if key not in {"title", "variant"}:
            lines.append(f"{key}: {value}")

    lines.extend(format_statistics("ALL BOOKS", analyze_books(books)))
    lines.append("")
    lines.extend(format_statistics("SELECTED BOOKS", analyze_books(selected)))
    lines.extend(["", "Selected records:"])

    if selected:
        for book in sorted(selected, key=Book.sort_key):
            lines.append(
                f"  {book.year} | "
                f"{book.title} | "
                f"{book.author} | "
                f"{book.pages} pages | "
                f"{book.genre}"
            )
    else:
        lines.append("  No matching records")

    return "\n".join(lines) + "\n"


def generate_object_report(
    books: list[Book],
    min_year: int = 2020,
) -> str:
    """Generate additional object-oriented statistics."""
    lines = ["Object-oriented library report", "=" * 50]

    groups = (
        ("ALL BOOKS", books),
        ("SELECTED BOOKS", filter_books(books, min_year)),
    )

    for heading, records in groups:
        summary = summarize_books(records)

        lines.extend(
            [
                "",
                heading,
                "-" * 50,
                f"Book count: {summary.count}",
                f"Top author: {summary.top_author or 'N/A'}",
                f"Total reading time: {summary.total_reading_time:.2f} min",
            ]
        )

        for book in sorted(records, key=Book.sort_key):
            lines.append(f"  {book.title} | {book.reading_time():.2f} min")

    return "\n".join(lines) + "\n"


def write_report(
    path: str | Path,
    content: str,
) -> None:
    """Write the report to a UTF-8 text file."""
    destination = Path(path)

    try:
        destination.parent.mkdir(parents=True, exist_ok=True)

        with ManagedTextFile(
            destination,
            mode="w",
            encoding="utf-8",
            newline="\n",
        ) as file:
            file.write(content)

    except OSError as exc:
        raise DataError(f"Cannot write report: {destination}") from exc
