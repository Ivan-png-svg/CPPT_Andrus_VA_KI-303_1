"""Tests for deterministic report generation and file writing."""

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.reporting import generate_report, write_report


@pytest.fixture
def books():
    return [
        {
            "title": "Old Book",
            "author": "Author B",
            "year": 2019,
            "pages": 100,
            "genre": "Novel",
        },
        {
            "title": "New Book",
            "author": "Author A",
            "year": 2020,
            "pages": 300,
            "genre": "History",
        },
    ]


def test_report_content(books):
    report = generate_report(books)

    assert "Variant: 1" in report
    assert "Filter: year >= 2020" in report
    assert "ALL BOOKS" in report
    assert "SELECTED BOOKS" in report
    assert "Book count: 2" in report
    assert "Book count: 1" in report
    assert "Total pages: 400" in report
    assert "Total pages: 300" in report
    assert "Longest book: New Book (300 pages)" in report
    assert "  History: 1" in report
    assert "  Novel: 1" in report


def test_selected_records(books):
    report = generate_report(books)
    selected = report.split("Selected records:")[1]

    assert "New Book" in selected
    assert "Old Book" not in selected


def test_empty_report():
    report = generate_report([])

    assert "Book count: 0" in report
    assert "Total pages: 0" in report
    assert "Longest book: N/A" in report
    assert "No matching records" in report


def test_no_matches(books):
    report = generate_report(books, min_year=2030)

    assert "Filter: year >= 2030" in report
    assert "No matching records" in report


def test_deterministic_report(books):
    assert generate_report(books) == generate_report(list(reversed(books)))


def test_custom_metadata(books):
    report = generate_report(
        books,
        title="Custom title",
        author="Andrus",
    )

    assert report.startswith("Custom title\n")
    assert "author: Andrus" in report


def test_write_report(tmp_path, books):
    path = tmp_path / "reports" / "report.txt"
    report = generate_report(books)

    write_report(path, report)

    assert path.read_text(encoding="utf-8") == report
    assert b"\r\n" not in path.read_bytes()


def test_utf8_report(tmp_path):
    path = tmp_path / "unicode.txt"
    content = "Unicode: \u041a\u043e\u0431\u0437\u0430\u0440\n"

    write_report(path, content)

    assert path.read_bytes() == content.encode("utf-8")


def test_write_error(tmp_path):
    with pytest.raises(DataError, match="Cannot write report") as exc:
        write_report(tmp_path, "Report")

    assert isinstance(exc.value.__cause__, OSError)


def test_report_default_args_and_kwargs(books):
    assert generate_report(books[:1], 2020, books[1], title="Custom") == (
        generate_report(books, title="Custom")
    )
    assert generate_report(books[:1], 2020, books[1]) == generate_report(books)
    assert "Filter: year >= 2021" in generate_report(books[:1], 2021, books[1])
