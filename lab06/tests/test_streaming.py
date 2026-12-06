"""Tests for streaming CSV analysis."""

from collections.abc import Iterator

import pytest

from kzp_lab06.analysis import analyze_books, filter_books
from kzp_lab06.benchmark import create_large_csv, measure_memory
from kzp_lab06.errors import DataError
from kzp_lab06.loader import iter_books, load_books
from kzp_lab06.streaming import analyze_csv_stream, analyze_stream

HEADER = "title,author,year,pages,genre\n"


@pytest.fixture
def csv_file(tmp_path):
    path = tmp_path / "books.csv"

    path.write_text(
        HEADER
        + "Book A,Author A,2019,100,Novel\n"
        + "Book B,Author A,2020,200,Novel\n"
        + "Book C,Author B,2024,300,History\n",
        encoding="utf-8",
    )

    return path


def test_iterator_type(csv_file):
    records = iter_books(csv_file)

    assert isinstance(records, Iterator)
    assert next(records)["title"] == "Book A"

    records.close()


def test_iterator_matches_loader(csv_file):
    assert list(iter_books(csv_file)) == load_books(csv_file)


def test_stream_matches_standard(csv_file):
    expected = analyze_books(filter_books(load_books(csv_file)))

    assert analyze_csv_stream(csv_file) == expected


def test_unfiltered_stream(csv_file):
    assert analyze_stream(iter_books(csv_file)) == analyze_books(load_books(csv_file))


def test_stream_custom_year(csv_file):
    result = analyze_csv_stream(csv_file, min_year=2024)

    assert result["count"] == 1
    assert result["total_pages"] == 300


def test_stream_no_matches(csv_file):
    result = analyze_csv_stream(csv_file, min_year=2030)

    assert result == analyze_books([])


def test_stream_empty_file(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text(HEADER, encoding="utf-8")

    assert analyze_csv_stream(path) == analyze_books([])


def test_stream_invalid_record(tmp_path):
    path = tmp_path / "invalid.csv"

    path.write_text(
        HEADER + "Book,Author,abc,100,Novel\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Invalid integer"):
        analyze_csv_stream(path)


def test_stream_missing_file(tmp_path):
    with pytest.raises(DataError, match="Cannot read file"):
        analyze_csv_stream(tmp_path / "missing.csv")


def test_stream_longest_book_tie(tmp_path):
    path = tmp_path / "tie.csv"

    path.write_text(
        HEADER
        + "Book Z,Author A,2020,300,Novel\n"
        + "Book A,Author B,2021,300,Novel\n",
        encoding="utf-8",
    )

    result = analyze_csv_stream(path)

    assert result["longest_book"]["title"] == "Book A"


def test_generated_dataset(tmp_path):
    path = tmp_path / "generated.csv"

    create_large_csv(path, count=1000)

    records = load_books(path)

    assert len(records) == 1000
    assert analyze_csv_stream(path) == analyze_books(filter_books(records))


def test_memory_measurement(csv_file):
    result, peak = measure_memory(lambda: analyze_csv_stream(csv_file))

    assert result == analyze_csv_stream(csv_file)
    assert peak > 0
