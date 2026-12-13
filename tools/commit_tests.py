"""Choose one unittest discovery pattern for a bounded publisher commit."""

import re
import sys
import unittest
from fnmatch import fnmatchcase

FULL = "test*.py"
SHARED = {"test_codex_activation.py", "test_codex_candidate.py", "test_verification.py"}
AREAS = {
    "test_records*.py": ("src/gzlite/records/*.py",),
    "test_codex*.py": ("src/gzlite/codex_candidate.py", "src/gzlite/codex_operations.py"),
    "test_verification*.py": ("src/gzlite/verification.py", "src/gzlite/verification_unittest.py"),
    "test_catalog.py": ("src/gzlite/catalog.py",),
    "test_vendor.py": ("src/gzlite/vendor.py",),
    "test_portability.py": ("src/gzlite/portability.py",),
    "test_release_check.py": ("src/gzlite/release_check.py",),
    "test_application_foundations.py": ("examples/application_foundations/src/*.py",),
}


def pattern(paths: list[str]) -> str:
    """Mixed, shared, unknown and all-files inputs take the full path."""
    single = paths[0] if len(paths) == 1 else ""
    name = single.removeprefix("tests/")
    if re.fullmatch(r"tests/test_\w+\.py", single) and name not in SHARED:
        return name
    for tests, sources in AREAS.items():
        rules = (*sources, f"tests/{tests}")
        if paths and all(any(fnmatchcase(p, rule) for rule in rules) for p in paths):
            return tests
    return FULL


if __name__ == "__main__":
    selected = pattern([path.replace("\\", "/") for path in sys.argv[1:]])
    print(f"unittest discovery: tests/{selected}", flush=True)
    unittest.main(module=None, argv=["unittest", "discover", "-s", "tests", "-p", selected])
