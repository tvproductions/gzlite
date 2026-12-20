"""Read the versioned application settings document without exposing values."""

import json
import math
from pathlib import Path
from typing import cast


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    values: dict[str, object] = {}
    for name, value in pairs:
        if name in values:
            raise ValueError("duplicate key")
        values[name] = value
    return values


def _finite_float(text: str) -> float:
    value = float(text)
    if not math.isfinite(value):
        raise ValueError("nonfinite number")
    return value


def read_settings_document(path: Path) -> dict[str, object]:
    """Require a JSON object with a positive integer schema version."""
    if not path.is_file():
        raise ValueError(f"{path.name}: required settings file is missing or is not a regular file")
    try:
        parsed = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_unique_object,
            parse_float=_finite_float,
            parse_constant=_finite_float,
        )
    except OSError, ValueError, RecursionError:
        raise ValueError(f"{path.name}: unreadable or invalid JSON settings") from None
    if not isinstance(parsed, dict):
        raise ValueError(f"{path.name}: expected a JSON settings object")
    values = cast("dict[str, object]", parsed)
    version = values.get("schema_version")
    if type(version) is not int or version < 1:
        raise ValueError(f"{path.name}: schema_version must be a positive integer")
    return values
