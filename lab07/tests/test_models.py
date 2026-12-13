"""Tests for the object-oriented library model."""

from dataclasses import FrozenInstanceError

import pytest

from kzp_lab07.models import AudioBook, BookSummary, PrintedBook


def make_book():
    """Create a valid printed book."""
    return PrintedBook("Test", "Author", 2024, 200, "Novel")


def test_constructor():
    book = make_book()

    assert book.title == "Test"
    assert book.author == "Author"
    assert book.year == 2024
    assert book.pages == 200
    assert book.genre == "Novel"


@pytest.mark.parametrize("field", ["pages", "year"])
def test_setter_boundary(field):
    book = make_book()

    setattr(book, field, 1)
    assert getattr(book, field) == 1


@pytest.mark.parametrize("field", ["pages", "year"])
@pytest.mark.parametrize("value", [0, -1, 1.5, True, "100", None])
def test_invalid_setter(field, value):
    book = make_book()
    original = getattr(book, field)

    with pytest.raises((ValueError, TypeError)):
        setattr(book, field, value)

    assert getattr(book, field) == original


@pytest.mark.parametrize("index", [0, 1, 4])
def test_empty_text(index):
    values = ["Test", "Author", 2024, 200, "Novel"]
    values[index] = "   "

    with pytest.raises((ValueError, TypeError)):
        PrintedBook(*values)


def test_string_representation():
    book = make_book()

    assert str(book) == "Test - Author (2024)"
    assert "PrintedBook" in repr(book)
    assert "Test" in repr(book)


def test_duplicate_equality():
    assert make_book() == make_book()


def test_different_books():
    first = make_book()
    second = make_book()
    second.pages = 300

    assert first != second


def test_different_subtypes():
    printed = make_book()
    audio = AudioBook("Test", "Author", 2024, 200, "Novel", 350)

    assert printed != audio


def test_audio_equality():
    first = AudioBook("Test", "Author", 2024, 200, "Novel", 350)
    second = AudioBook("Test", "Author", 2024, 200, "Novel", 350)
    third = AudioBook("Test", "Author", 2024, 200, "Novel", 400)

    assert first == second
    assert first != third


def test_sort_key():
    first = PrintedBook("B", "Author", 2024, 100, "Novel")
    second = PrintedBook("A", "Author", 2024, 100, "Novel")

    assert sorted([first, second], key=PrintedBook.sort_key) == [
        second,
        first,
    ]


def test_polymorphic_reading_time():
    printed = make_book()
    audio = AudioBook("Test", "Author", 2024, 200, "Novel", 350)

    assert printed.reading_time() == 100.0
    assert audio.reading_time() == 350.0


@pytest.mark.parametrize(
    "duration",
    [0, -1, True, "100", None, float("inf"), float("nan")],
)
def test_invalid_audio_duration(duration):
    with pytest.raises((ValueError, TypeError)):
        AudioBook("Test", "Author", 2024, 200, "Novel", duration)


def test_frozen_dataclass():
    summary = BookSummary(2, "Author", 450.0)

    assert summary.count == 2
    assert summary.top_author == "Author"
    assert summary.total_reading_time == 450.0

    with pytest.raises(FrozenInstanceError):
        summary.count = 10
