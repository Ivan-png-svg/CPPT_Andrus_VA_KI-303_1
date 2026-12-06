"""Command-line interface for library CSV analysis."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_books
from kzp_lab06.reporting import generate_report, write_report


def create_parser() -> argparse.ArgumentParser:
    """Configure command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Library CSV analysis - Lab 6, Variant 1",
    )

    parser.add_argument(
        "--input",
        type=Path,
        required=True,
        help="Path to the input CSV file",
    )

    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Path to the output text report",
    )

    parser.add_argument(
        "--min-year",
        type=int,
        default=2020,
        help="Minimum publication year (default: 2020)",
    )

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the application and return an exit code."""
    parser = create_parser()
    args = parser.parse_args(argv)

    try:
        if args.min_year <= 0:
            raise DataError(
                "Minimum year must be positive",
                field="min-year",
            )

        if args.input.resolve() == args.output.resolve():
            raise DataError("Input and output paths must be different")

        books = load_books(args.input)
        report = generate_report(
            books,
            min_year=args.min_year,
        )

        write_report(args.output, report)

    except (DataError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Processed books: {len(books)}")
    print(f"Report saved: {args.output}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
