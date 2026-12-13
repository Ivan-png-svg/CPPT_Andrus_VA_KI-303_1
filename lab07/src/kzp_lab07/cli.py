"""Command-line interface for Lab 7 library analysis."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_books, load_metadata
from kzp_lab07.reporting import (
    generate_object_report,
    generate_report,
    write_report,
)


def create_parser() -> argparse.ArgumentParser:
    """Configure command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Library CSV analysis - Lab 7, Variant 1",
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
        help="Path to the compatible text report",
    )

    parser.add_argument(
        "--min-year",
        type=int,
        default=2020,
        help="Minimum publication year (default: 2020)",
    )

    parser.add_argument(
        "--metadata",
        type=Path,
        help="Optional audiobook metadata JSON",
    )

    parser.add_argument(
        "--object-output",
        type=Path,
        help="Path to the object-oriented report",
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

        paths = [args.input, args.output]

        if args.metadata is not None:
            paths.append(args.metadata)

        if args.object_output is not None:
            paths.append(args.object_output)

        resolved = [path.resolve() for path in paths]

        if len(resolved) != len(set(resolved)):
            raise DataError("Input and output paths must be different")

        metadata = load_metadata(args.metadata) if args.metadata is not None else None

        books = load_books(args.input, metadata)

        write_report(
            args.output,
            generate_report(books, min_year=args.min_year),
        )

        if args.object_output is not None:
            write_report(
                args.object_output,
                generate_object_report(
                    books,
                    min_year=args.min_year,
                ),
            )

    except (DataError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Processed books: {len(books)}")
    print(f"Report saved: {args.output}")

    if args.object_output is not None:
        print(f"Object report saved: {args.object_output}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
