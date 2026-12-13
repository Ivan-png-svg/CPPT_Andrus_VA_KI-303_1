"""Object-oriented library model for Lab 7, Variant 1."""

from dataclasses import dataclass
from math import isfinite
from typing import Protocol


class Readable(Protocol):
    """Common contract for library objects."""

    @property
    def title(self) -> str:
        """Return the book title."""
        ...

    @property
    def author(self) -> str:
        """Return the author."""
        ...

    def reading_time(self) -> float:
        """Return reading time in minutes."""
        ...


class Book:
    """Base library entity with validated state."""

    def __init__(
        self,
        title: str,
        author: str,
        year: int,
        pages: int,
        genre: str,
    ) -> None:
        self._title = self._validate_text(title)
        self._author = self._validate_text(author)
        self._genre = self._validate_text(genre)
        self.year = year
        self.pages = pages

    @staticmethod
    def _validate_text(value: str) -> str:
        """Validate and normalize text."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Expected non-empty text")
        return " ".join(value.split())

    @staticmethod
    def _validate_integer(value: int) -> int:
        """Validate a positive integer."""
        if type(value) is not int or value <= 0:
            raise ValueError("Expected a positive integer")
        return value

    @property
    def title(self) -> str:
        """Return the book title."""
        return self._title

    @property
    def author(self) -> str:
        """Return the book author."""
        return self._author

    @property
    def genre(self) -> str:
        """Return the book genre."""
        return self._genre

    @property
    def year(self) -> int:
        """Return the publication year."""
        return self._year

    @year.setter
    def year(self, value: int) -> None:
        """Validate and update the publication year."""
        self._year = self._validate_integer(value)

    @property
    def pages(self) -> int:
        """Return the number of pages."""
        return self._pages

    @pages.setter
    def pages(self, value: int) -> None:
        """Validate and update the number of pages."""
        self._pages = self._validate_integer(value)

    def reading_time(self) -> float:
        """Define the operation implemented by subtypes."""
        raise NotImplementedError

    def sort_key(self) -> tuple:
        """Return a deterministic ordering key."""
        return (
            self.year,
            self.title,
            self.author,
            self.pages,
            self.genre,
        )

    def __str__(self) -> str:
        return f"{self.title} - {self.author} ({self.year})"

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}("
            f"title={self.title!r}, author={self.author!r}, "
            f"year={self.year!r}, pages={self.pages!r}, "
            f"genre={self.genre!r})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Book):
            return NotImplemented
        return type(self) is type(other) and self.__dict__ == other.__dict__


class PrintedBook(Book):
    """Printed book with page-based reading time."""

    def reading_time(self) -> float:
        """Calculate reading time at two pages per minute."""
        return self.pages / 2.0


class AudioBook(Book):
    """Audio book with explicit playback duration."""

    def __init__(
        self,
        title: str,
        author: str,
        year: int,
        pages: int,
        genre: str,
        duration_minutes: float,
    ) -> None:
        super().__init__(title, author, year, pages, genre)
        self.duration_minutes = duration_minutes

    @property
    def duration_minutes(self) -> float:
        """Return the audiobook duration in minutes."""
        return self._duration_minutes

    @duration_minutes.setter
    def duration_minutes(self, value: float) -> None:
        """Validate and update the audiobook duration."""
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not isfinite(value)
            or value <= 0
        ):
            raise ValueError("Expected a positive finite duration")
        self._duration_minutes = float(value)

    def reading_time(self) -> float:
        """Return the audio playback duration."""
        return self.duration_minutes

    def __repr__(self) -> str:
        return f"{super().__repr__()[:-1]}, duration_minutes={self.duration_minutes!r})"


@dataclass(frozen=True)
class BookSummary:
    """Immutable library summary."""

    count: int
    top_author: str | None
    total_reading_time: float
