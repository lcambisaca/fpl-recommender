"""Structural checks for FPL bootstrap responses."""


def validate_bootstrap_data(data: dict) -> None:
    """Raise ValueError if any required dataset is missing, malformed or empty."""
    if not isinstance(data, dict):
        raise ValueError("Expected the FPL bootstrap response to be a dictionary.")

    for key in ("elements", "teams", "element_types", "events"):
        if key not in data:
            raise ValueError(f"Missing required FPL dataset '{key}'.")

        records = data[key]
        if not isinstance(records, list):
            raise ValueError(f"FPL dataset '{key}' must be a list.")
        if not records:
            raise ValueError(f"FPL dataset '{key}' is empty.")
