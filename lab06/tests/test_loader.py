"""Tests for CSV loading and validation."""

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_books

HEADER = "title,author,year,pages,genre\n"


def test_valid_csv(tmp_path):
    path = tmp_path / "valid.csv"
    path.write_text(
        HEADER + "Book,Author,2020,250,Novel\n",
        encoding="utf-8",
    )

    assert load_books(path) == [
        {
            "title": "Book",
            "author": "Author",
            "year": 2020,
            "pages": 250,
            "genre": "Novel",
        }
    ]


def test_empty_dataset(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text(HEADER, encoding="utf-8")

    assert load_books(path) == []


def test_missing_header(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("", encoding="utf-8")

    with pytest.raises(DataError, match="Missing CSV header"):
        load_books(path)


@pytest.mark.parametrize(
    ("record", "field"),
    [
        ("Book,Author,abc,250,Novel", "year"),
        ("Book,Author,2020,abc,Novel", "pages"),
        ("Book,Author,2020,0,Novel", "pages"),
        ("Book,Author,-2020,250,Novel", "year"),
    ],
)
def test_invalid_number(tmp_path, record, field):
    path = tmp_path / "invalid.csv"
    path.write_text(
        HEADER + record + "\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError) as exc_info:
        load_books(path)

    assert exc_info.value.row == 2
    assert exc_info.value.field == field


def test_exception_cause(tmp_path):
    path = tmp_path / "invalid.csv"
    path.write_text(
        HEADER + "Book,Author,abc,250,Novel\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError) as exc_info:
        load_books(path)

    assert isinstance(exc_info.value.__cause__, ValueError)


def test_missing_column(tmp_path):
    path = tmp_path / "missing.csv"
    path.write_text(
        "title,author,year,pages\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Missing required columns"):
        load_books(path)


@pytest.mark.parametrize(
    ("record", "field"),
    [
        (",Author,2020,250,Novel", "title"),
        ("Book,,2020,250,Novel", "author"),
        ("Book,Author,,250,Novel", "year"),
        ("Book,Author,2020,,Novel", "pages"),
        ("Book,Author,2020,250,", "genre"),
        ("Book,Author,2020,250", "genre"),
    ],
)
def test_missing_value(tmp_path, record, field):
    path = tmp_path / "missing.csv"
    path.write_text(
        HEADER + record + "\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError) as exc_info:
        load_books(path)

    assert exc_info.value.row == 2
    assert exc_info.value.field == field


def test_quoted_comma(tmp_path):
    path = tmp_path / "quoted.csv"
    path.write_text(
        HEADER + '"History, Culture",Author,2024,300,History\n',
        encoding="utf-8",
    )

    assert load_books(path)[0]["title"] == "History, Culture"


def test_text_normalization(tmp_path):
    path = tmp_path / "spaces.csv"
    path.write_text(
        HEADER + "  My   Book  , Author ,2020,250, Novel \n",
        encoding="utf-8",
    )

    book = load_books(path)[0]

    assert book["title"] == "My Book"
    assert book["author"] == "Author"
    assert book["genre"] == "Novel"


def test_malformed_csv(tmp_path):
    path = tmp_path / "malformed.csv"
    path.write_text(
        HEADER + '"Unclosed title,Author,2020,250,Novel\n',
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Invalid CSV format"):
        load_books(path)


def test_extra_values(tmp_path):
    path = tmp_path / "extra.csv"
    path.write_text(
        HEADER + "Book,Author,2020,250,Novel,Extra\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Unexpected extra values"):
        load_books(path)


def test_duplicate_columns(tmp_path):
    path = tmp_path / "duplicate.csv"
    path.write_text(
        "title,author,year,pages,genre,genre\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Duplicate column names"):
        load_books(path)


def test_missing_file(tmp_path):
    with pytest.raises(DataError, match="Cannot read file"):
        load_books(tmp_path / "nonexistent.csv")


def test_invalid_encoding(tmp_path):
    path = tmp_path / "encoding.csv"
    path.write_bytes(b"\xff\xfe\xff")

    with pytest.raises(DataError, match="Invalid UTF-8 encoding"):
        load_books(path)
