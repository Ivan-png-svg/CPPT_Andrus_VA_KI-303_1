"""Custom context manager for UTF-8 text files."""

from pathlib import Path
from types import TracebackType
from typing import TextIO


class ManagedTextFile:
    """Manage the lifetime of an opened text file."""

    def __init__(
        self,
        path: str | Path,
        mode: str = "r",
        encoding: str = "utf-8",
        newline: str | None = None,
    ) -> None:
        self.path = Path(path)
        self.mode = mode
        self.encoding = encoding
        self.newline = newline
        self.file: TextIO | None = None

    def __enter__(self) -> TextIO:
        """Open and return the file."""
        self.file = self.path.open(
            mode=self.mode,
            encoding=self.encoding,
            newline=self.newline,
        )
        return self.file

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool:
        """Close the file without suppressing exceptions."""
        if self.file is not None:
            self.file.close()

        return False
