"""Load validated library objects from CSV files."""

import csv
import json
from collections.abc import Iterator
from math import isfinite
from pathlib import Path

from kzp_lab07.errors import DataError
from kzp_lab07.models import AudioBook, Book, PrintedBook

REQUIRED_FIELDS = ("title", "author", "year", "pages", "genre")


def load_metadata(path: str | Path) -> dict[str, float]:
    """Load optional audiobook durations in minutes."""
    try:
        with Path(path).open(encoding="utf-8-sig") as file:
            metadata = json.load(file)

        if not isinstance(metadata, dict):
            raise ValueError("Expected a JSON object")

        for key, duration in metadata.items():
            if (
                not isinstance(key, str)
                or not key.strip()
                or isinstance(duration, bool)
                or not isinstance(duration, (int, float))
                or duration <= 0
                or not isfinite(duration)
            ):
                raise ValueError(f"Invalid audiobook duration for {key!r}")

        for key, duration in metadata.items():
            if (
                not isinstance(key, str)
                or not key.strip()
                or isinstance(duration, bool)
                or not isinstance(duration, (int, float))
                or duration <= 0
                or not isfinite(duration)
            ):
                raise ValueError(f"Invalid audiobook duration for {key!r}")

        return metadata

    except (OSError, ValueError, OverflowError) as exc:
        raise DataError(f"Invalid audiobook metadata: {path}") from exc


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
    """Validate the CSV header."""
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
    metadata: dict[str, float] | None = None,
) -> Book:
    """Convert a CSV record into the appropriate book subtype."""
    if None in record:
        raise DataError("Unexpected extra values", row=row)

    title = parse_text(record.get("title"), row, "title")
    author = parse_text(record.get("author"), row, "author")
    year = parse_integer(record.get("year"), row, "year")
    pages = parse_integer(record.get("pages"), row, "pages")
    genre = parse_text(record.get("genre"), row, "genre")

    key = f"{title}|{author}|{year}"

    try:
        if metadata is not None and key in metadata:
            return AudioBook(title, author, year, pages, genre, metadata[key])

        return PrintedBook(title, author, year, pages, genre)

    except ValueError as exc:
        raise DataError(str(exc), row=row) from exc


def iter_books(
    path: str | Path,
    metadata: dict[str, float] | None = None,
) -> Iterator[Book]:
    """Yield validated book objects from a CSV file."""
    source = Path(path)
    row = 1

    try:
        with source.open(
            mode="r",
            encoding="utf-8-sig",
            newline="",
        ) as file:
            reader = csv.DictReader(file, strict=True)
            validate_header(reader.fieldnames)

            try:
                for record in reader:
                    row = reader.line_num
                    yield parse_book(record, row, metadata)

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


def load_books(
    path: str | Path,
    metadata: dict[str, float] | None = None,
) -> list[Book]:
    """Load all validated book objects."""
    return list(iter_books(path, metadata))
