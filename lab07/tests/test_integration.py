"""Integration tests for Lab 7."""

import json
from pathlib import Path

import pytest

from kzp_lab07.cli import main
from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_books, load_metadata
from kzp_lab07.models import AudioBook, PrintedBook
from kzp_lab07.reporting import generate_object_report, generate_report

HEADER = "title,author,year,pages,genre\n"


@pytest.fixture
def source(tmp_path):
    path = tmp_path / "books.csv"
    path.write_text(
        HEADER
        + "Book A,Author A,2020,200,Novel\n"
        + "Book B,Author B,2024,300,History\n",
        encoding="utf-8",
    )
    return path


def test_loader_subtypes(source):
    books = load_books(source, {"Book B|Author B|2024": 350})

    assert isinstance(books[0], PrintedBook)
    assert isinstance(books[1], AudioBook)
    assert books[0].reading_time() == 100
    assert books[1].reading_time() == 350


def test_loader_duplicate_objects(tmp_path):
    path = tmp_path / "duplicates.csv"
    record = "Book,Author,2024,200,Novel\n"
    path.write_text(HEADER + record * 2, encoding="utf-8")

    first, second = load_books(path)

    assert first == second
    assert first is not second


def test_valid_metadata(tmp_path):
    path = tmp_path / "metadata.json"
    data = {"Book B|Author B|2024": 350}
    path.write_text(json.dumps(data), encoding="utf-8")

    assert load_metadata(path) == data


@pytest.mark.parametrize(
    "value",
    [0, -1, True, None, "350", float("inf"), float("nan")],
)
def test_invalid_metadata(tmp_path, value):
    path = tmp_path / "metadata.json"
    path.write_text(
        json.dumps({"Book|Author|2024": value}),
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Invalid audiobook metadata"):
        load_metadata(path)


@pytest.mark.parametrize("content", ["{broken", "[]", "null"])
def test_malformed_metadata(tmp_path, content):
    path = tmp_path / "metadata.json"
    path.write_text(content, encoding="utf-8")

    with pytest.raises(DataError):
        load_metadata(path)


def test_missing_metadata(tmp_path):
    with pytest.raises(DataError):
        load_metadata(tmp_path / "missing.json")


def test_legacy_report_equivalence(source):
    printed = load_books(source)
    mixed = load_books(source, {"Book B|Author B|2024": 350})

    assert generate_report(printed) == generate_report(mixed)


def test_object_report(source):
    books = load_books(source, {"Book B|Author B|2024": 350})
    report = generate_object_report(books)

    assert "Author A" in report
    assert "450.00" in report
    assert "Book A" in report
    assert "Book B" in report


def test_cli_object_output(source, tmp_path):
    metadata = tmp_path / "metadata.json"
    metadata.write_text(
        json.dumps({"Book B|Author B|2024": 350}),
        encoding="utf-8",
    )

    output = tmp_path / "report.txt"
    object_output = tmp_path / "object_report.txt"

    assert (
        main(
            [
                "--input",
                str(source),
                "--output",
                str(output),
                "--metadata",
                str(metadata),
                "--object-output",
                str(object_output),
            ]
        )
        == 0
    )

    assert output.exists()
    assert object_output.exists()
    assert "450.00" in object_output.read_text(encoding="utf-8")


def test_cli_output_collision(source, tmp_path):
    output = tmp_path / "report.txt"

    assert (
        main(
            [
                "--input",
                str(source),
                "--output",
                str(output),
                "--object-output",
                str(output),
            ]
        )
        == 1
    )

    assert not output.exists()


def test_control_report():
    root = Path(__file__).resolve().parents[1]
    source = root / "data" / "input.csv"
    metadata = load_metadata(root / "data" / "audiobooks.json")
    expected = root / "tests" / "fixtures" / "baseline_report.txt"

    books = load_books(source, metadata)

    assert len(books) >= 6
    assert any(isinstance(book, PrintedBook) for book in books)
    assert any(isinstance(book, AudioBook) for book in books)
    assert generate_report(books).encode("utf-8") == expected.read_bytes()
