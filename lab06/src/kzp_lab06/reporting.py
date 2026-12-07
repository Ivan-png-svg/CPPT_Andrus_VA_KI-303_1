"""Generate and save deterministic library analysis reports."""

from pathlib import Path

from kzp_lab06.analysis import (
    Statistics,
    analyze_books,
    filter_books,
    report_options,
)
from kzp_lab06.errors import DataError
from kzp_lab06.loader import Book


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
        lines.append(f"Longest book: {longest['title']} ({longest['pages']} pages)")

    lines.append("")
    lines.append("Books by genre:")

    if statistics["genre_counts"]:
        for genre, count in sorted(statistics["genre_counts"].items()):
            lines.append(f"  {genre}: {count}")
    else:
        lines.append("  No data")

    lines.append("")
    lines.append("Authors:")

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
    """Generate a report for all and selected books."""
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

    lines.extend(
        format_statistics(
            "ALL BOOKS",
            analyze_books(books),
        )
    )

    lines.append("")

    lines.extend(
        format_statistics(
            "SELECTED BOOKS",
            analyze_books(selected),
        )
    )

    lines.extend(["", "Selected records:"])

    if selected:
        for book in sorted(
            selected,
            key=lambda item: (
                item["year"],
                item["title"],
                item["author"],
                item["pages"],
                item["genre"],
            ),
        ):
            lines.append(
                f"  {book['year']} | "
                f"{book['title']} | "
                f"{book['author']} | "
                f"{book['pages']} pages | "
                f"{book['genre']}"
            )
    else:
        lines.append("  No matching records")

    return "\n".join(lines) + "\n"


def write_report(
    path: str | Path,
    content: str,
) -> None:
    """Write the report to a UTF-8 text file."""
    destination = Path(path)

    try:
        destination.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with destination.open(
            mode="w",
            encoding="utf-8",
            newline="\n",
        ) as file:
            file.write(content)

    except OSError as exc:
        raise DataError(f"Cannot write report: {destination}") from exc
