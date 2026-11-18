"""Data loading, validation and person-level joins for the ML pipeline."""

from core.data.pipeline import (
    build_person_level,
    inspect_data,
    load_tables,
    validate_tables,
    write_data_profile,
)

__all__ = [
    "build_person_level",
    "inspect_data",
    "load_tables",
    "validate_tables",
    "write_data_profile",
]


if __name__ == "__main__":
    from core.data.pipeline import inspect_data

    result = inspect_data()
    print(f"Loaded {len(result['tables'])} tables; person-level rows: {len(result['people']):,}")
    print(f"Data profile written to: {result['report_path']}")
