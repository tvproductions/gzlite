"""Select focused unittest checks for a bounded publisher commit."""

import re
import subprocess
import sys
import unittest
from fnmatch import fnmatchcase
from pathlib import Path

FULL = "test*.py"
LOCK_CHECKS = {
    "uv.lock": "test_publisher",
    "baselines/xplane/uv.lock": "test_xplane",
    "examples/field-workspace/uv.lock": "test_workspace",
}
INSTRUCTION_PATHS = {
    "templates/AGENTS-gzlite.MD",
    "src/gzlite/resources/templates/AGENTS-gzlite.MD",
}
MAINTENANCE_PATHS = {
    *LOCK_CHECKS,
    *INSTRUCTION_PATHS,
    "tools/commit_tests.py",
    "tests/test_commit_tests.py",
}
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


class LockChecks(unittest.TestCase):
    """Check the affected manifests without syncing an environment."""

    def check_lock(self, directory: str) -> None:
        result = subprocess.run(
            ["uv", "lock", "--check", "--no-python-downloads", "--directory", directory],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_publisher(self) -> None:
        self.check_lock(".")

    def test_xplane(self) -> None:
        self.check_lock("baselines/xplane")

    def test_workspace(self) -> None:
        self.check_lock("examples/field-workspace")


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


def test_arguments(paths: list[str]) -> list[str]:
    """Route the known maintenance inputs to their lock and instruction checks."""
    if not paths or not set(paths) <= MAINTENANCE_PATHS:
        return ["discover", "-s", "tests", "-p", pattern(paths)]
    selected = ["test_commit_tests"]
    if INSTRUCTION_PATHS.intersection(paths):
        selected.extend(
            [
                "test_starter.AdoptionTests.test_new_adopter_uses_gzlite_fragment",
                "test_starter.AdoptionTests.test_wheel_resources_match_authoritative_checkout",
            ]
        )
    selected.extend(
        f"tools.commit_tests.LockChecks.{test}"
        for path, test in LOCK_CHECKS.items()
        if path in paths
    )
    return selected


if __name__ == "__main__":
    paths = [path.replace("\\", "/") for path in sys.argv[1:]]
    arguments = test_arguments(paths)
    if arguments[0] != "discover":
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
    print("unittest selection:", " ".join(arguments), flush=True)
    unittest.main(module=None, argv=["unittest", *arguments])
