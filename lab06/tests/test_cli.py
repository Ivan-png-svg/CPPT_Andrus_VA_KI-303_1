"""Tests for the command-line interface."""

import subprocess
import sys

import pytest

from kzp_lab06.cli import main

HEADER = "title,author,year,pages,genre\n"


@pytest.fixture
def input_file(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text(
        HEADER + "Book,Author,2020,250,Novel\n",
        encoding="utf-8",
    )
    return path


def test_cli_success(input_file, tmp_path, capsys):
    output = tmp_path / "report.txt"

    result = main(
        [
            "--input",
            str(input_file),
            "--output",
            str(output),
        ]
    )

    assert result == 0
    assert output.exists()
    assert "Processed books: 1" in capsys.readouterr().out


def test_cli_missing_file(tmp_path, capsys):
    output = tmp_path / "report.txt"

    result = main(
        [
            "--input",
            str(tmp_path / "missing.csv"),
            "--output",
            str(output),
        ]
    )

    assert result == 1
    assert not output.exists()
    assert "Cannot read file" in capsys.readouterr().err


def test_cli_invalid_csv(tmp_path, capsys):
    source = tmp_path / "invalid.csv"
    output = tmp_path / "report.txt"

    source.write_text(
        HEADER + "Book,Author,abc,250,Novel\n",
        encoding="utf-8",
    )

    result = main(
        [
            "--input",
            str(source),
            "--output",
            str(output),
        ]
    )

    assert result == 1
    assert not output.exists()
    assert "Invalid integer" in capsys.readouterr().err


def test_cli_same_paths(input_file, capsys):
    original = input_file.read_bytes()

    result = main(
        [
            "--input",
            str(input_file),
            "--output",
            str(input_file),
        ]
    )

    assert result == 1
    assert input_file.read_bytes() == original
    assert "must be different" in capsys.readouterr().err


def test_cli_custom_year(input_file, tmp_path):
    output = tmp_path / "report.txt"

    result = main(
        [
            "--input",
            str(input_file),
            "--output",
            str(output),
            "--min-year",
            "2025",
        ]
    )

    assert result == 0
    report = output.read_text(encoding="utf-8")
    assert "No matching records" in report


def test_cli_invalid_year(input_file, tmp_path, capsys):
    result = main(
        [
            "--input",
            str(input_file),
            "--output",
            str(tmp_path / "report.txt"),
            "--min-year",
            "0",
        ]
    )

    assert result == 1
    assert "Minimum year must be positive" in capsys.readouterr().err


def test_cli_missing_arguments():
    with pytest.raises(SystemExit) as exc:
        main([])

    assert exc.value.code == 2


def test_cli_module_execution(input_file, tmp_path):
    output = tmp_path / "report.txt"

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "kzp_lab06.cli",
            "--input",
            str(input_file),
            "--output",
            str(output),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )

    assert result.returncode == 0
    assert output.exists()


def test_cli_import_has_no_side_effects(tmp_path):
    result = subprocess.run(
        [sys.executable, "-c", "import kzp_lab06.cli"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == ""
    assert result.stderr == ""
    assert list(tmp_path.iterdir()) == []
