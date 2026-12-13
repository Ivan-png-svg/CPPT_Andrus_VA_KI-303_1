"""Tests for the custom context manager."""

import pytest

from kzp_lab07.resources import ManagedTextFile


def test_normal_closure(tmp_path):
    path = tmp_path / "test.txt"
    manager = ManagedTextFile(path, mode="w")

    with manager as file:
        assert not file.closed
        file.write("Hello")

    assert file.closed
    assert path.read_text(encoding="utf-8") == "Hello"


def test_closure_on_exception(tmp_path):
    path = tmp_path / "test.txt"
    manager = ManagedTextFile(path, mode="w")

    with pytest.raises(RuntimeError, match="Test exception"):
        with manager as file:
            assert not file.closed
            raise RuntimeError("Test exception")

    assert file.closed


def test_missing_file(tmp_path):
    manager = ManagedTextFile(tmp_path / "missing.txt")

    with pytest.raises(FileNotFoundError):
        with manager:
            pytest.fail("Unexpected successful opening")


def test_reading(tmp_path):
    path = tmp_path / "test.txt"
    path.write_text("Test data", encoding="utf-8")

    with ManagedTextFile(path) as file:
        assert file.read() == "Test data"

    assert file.closed
