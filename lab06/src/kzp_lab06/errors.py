"""Custom exceptions for CSV data validation."""


class DataError(ValueError):
    """Represent invalid CSV data with row and field information."""

    def __init__(
        self,
        message: str,
        *,
        row: int | None = None,
        field: str | None = None,
    ) -> None:
        self.row = row
        self.field = field
        self.message = message

        details = []

        if row is not None:
            details.append(f"row {row}")

        if field is not None:
            details.append(f"field '{field}'")

        prefix = ", ".join(details)
        super().__init__(f"{prefix}: {message}" if prefix else message)
