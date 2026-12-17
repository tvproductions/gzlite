"""Render the field report."""

from field_units import total
from packaging.utils import canonicalize_name


def main() -> None:
    """Print the report for the example measurements."""
    print(f"{canonicalize_name('Field_Report')}: {total((2, 3))}")
