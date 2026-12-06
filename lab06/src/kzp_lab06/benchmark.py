"""Compare memory usage of list-based and streaming analysis."""

import csv
import gc
import tracemalloc
from collections.abc import Callable
from pathlib import Path

from kzp_lab06.analysis import (
    Statistics,
    analyze_books,
    filter_books,
)
from kzp_lab06.loader import load_books
from kzp_lab06.streaming import analyze_csv_stream


def create_large_csv(
    path: Path,
    count: int = 100_000,
) -> None:
    """Generate a reproducible large CSV dataset."""
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:
        writer = csv.writer(file)

        writer.writerow(["title", "author", "year", "pages", "genre"])

        for index in range(count):
            writer.writerow(
                [
                    f"Book {index}",
                    f"Author {index % 100}",
                    2015 + index % 12,
                    100 + index % 500,
                    f"Genre {index % 10}",
                ]
            )


def measure_memory(
    operation: Callable[[], Statistics],
) -> tuple[Statistics, int]:
    """Return the analysis result and peak traced memory."""
    gc.collect()
    tracemalloc.start()

    try:
        result = operation()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    return result, peak


def main() -> int:
    """Run the memory comparison experiment."""
    path = Path("data/benchmark_large.csv")
    create_large_csv(path)

    standard, standard_peak = measure_memory(
        lambda: analyze_books(filter_books(load_books(path)))
    )

    streaming, streaming_peak = measure_memory(lambda: analyze_csv_stream(path))

    if standard != streaming:
        print("Error: analysis results differ")
        return 1

    reduction = (1 - streaming_peak / standard_peak) * 100

    print("Records: 100000")
    print(f"Selected records: {streaming['count']}")
    print("Results identical: True")
    print(f"Standard peak: {standard_peak / 1024 / 1024:.3f} MiB")
    print(f"Streaming peak: {streaming_peak / 1024 / 1024:.3f} MiB")
    print(f"Memory reduction: {reduction:.2f}%")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
