"""Load and validate library records from CSV files."""

import csv
from collections.abc import Iterator
from pathlib import Path
from typing import TypedDict

from kzp_lab06.errors import DataError

REQUIRED_FIELDS = ("title", "author", "year", "pages", "genre")


class Book(TypedDict):
    """Represent a validated library record."""

    title: str
    author: str
    year: int
    pages: int
    genre: str


def parse_text(value: str | None, row: int, field: str) -> str:
    """Normalize and validate a required text field."""
    if value is None or not value.strip():
        raise DataError("Missing required value", row=row, field=field)

    return " ".join(value.split())


def parse_integer(value: str | None, row: int, field: str) -> int:
    """Convert a required field to a positive integer."""
    text = parse_text(value, row, field)

    try:
        number = int(text)
    except ValueError as exc:
        raise DataError(
            f"Invalid integer: {text!r}",
            row=row,
            field=field,
        ) from exc

    if number <= 0:
        raise DataError(
            "Value must be positive",
            row=row,
            field=field,
        )

    return number


def validate_header(fieldnames: list[str] | None) -> None:
    """Validate the CSV header and required columns."""
    if not fieldnames:
        raise DataError("Missing CSV header", row=1)

    if len(fieldnames) != len(set(fieldnames)):
        raise DataError("Duplicate column names", row=1)

    missing = [field for field in REQUIRED_FIELDS if field not in fieldnames]

    if missing:
        raise DataError(
            f"Missing required columns: {', '.join(missing)}",
            row=1,
        )


def parse_book(
    record: dict[str, str | None],
    row: int,
) -> Book:
    """Convert a CSV record into a validated book."""
    if None in record:
        raise DataError("Unexpected extra values", row=row)

    return Book(
        title=parse_text(record.get("title"), row, "title"),
        author=parse_text(record.get("author"), row, "author"),
        year=parse_integer(record.get("year"), row, "year"),
        pages=parse_integer(record.get("pages"), row, "pages"),
        genre=parse_text(record.get("genre"), row, "genre"),
    )


def iter_books(path: str | Path) -> Iterator[Book]:
    """Yield validated books without loading the entire CSV."""
    source = Path(path)
    row = 1

    try:
        with source.open(
            mode="r",
            encoding="utf-8",
            newline="",
        ) as file:
            reader = csv.DictReader(file, strict=True)
            validate_header(reader.fieldnames)

            try:
                for record in reader:
                    row = reader.line_num
                    yield parse_book(record, row)
            except csv.Error as exc:
                raise DataError(
                    f"Invalid CSV format: {exc}",
                    row=reader.line_num,
                ) from exc

    except OSError as exc:
        raise DataError(f"Cannot read file: {source}") from exc
    except UnicodeError as exc:
        raise DataError(f"Invalid UTF-8 encoding: {source}") from exc
    except csv.Error as exc:
        raise DataError(
            f"Invalid CSV format: {exc}",
            row=row,
        ) from exc


def load_books(path: str | Path) -> list[Book]:
    """Load all validated books into a list."""
    return list(iter_books(path))
