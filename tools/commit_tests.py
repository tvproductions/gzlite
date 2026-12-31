"""Select focused unittest checks for a bounded publisher commit."""

import os
import re
import subprocess
import sys
import unittest
from fnmatch import fnmatchcase
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / "tests"
SMOKE = {"test_catalog", "test_commit_tests"}
LOCK_CHECKS = {
    "uv.lock": "test_publisher",
    "baselines/xplane/uv.lock": "test_xplane",
    "examples/field-workspace/uv.lock": "test_workspace",
}
INSTRUCTION_PATHS = {
    "templates/AGENTS-gzlite.MD",
    "src/gzlite/resources/templates/AGENTS-gzlite.MD",
}
SETTINGS_PATHS = {
    "settings.json",
    "src/gzlite/resources/settings.json",
    "src/gzlite/runtime_settings.py",
    "src/gzlite/settings_document.py",
    "src/gzlite/settings_worker.py",
    "src/gzlite/verification_settings.py",
}
AREAS = {
    "test_records*.py": "src/gzlite/records/*.py",
    "test_codex*.py": "src/gzlite/codex*.py",
    "test_verification*.py": "src/gzlite/verification*.py",
    "test_application_foundations.py": "examples/application_foundations/src/*.py",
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


def _owners(path: str) -> set[str]:
    if path in LOCK_CHECKS:
        return {"test_commit_tests", f"tools.commit_tests.LockChecks.{LOCK_CHECKS[path]}"}
    if path in INSTRUCTION_PATHS:
        return {
            "test_commit_tests",
            "test_starter.AdoptionTests.test_new_adopter_uses_gzlite_fragment",
            "test_starter.AdoptionTests.test_wheel_resources_match_authoritative_checkout",
        }
    if path in SETTINGS_PATHS:
        return {"test_settings_conformance", "test_verification"}
    if path.startswith("tests/") and not (ROOT / path).is_file():
        # CI diffs include the old names of deleted and renamed tests.
        return SMOKE
    if path in ("src/gzlite/update_transaction.py", "tests/test_update_transaction.py"):
        # Full discovery owns the exhaustive interruption and rollback matrix.
        return {
            "test_update_transaction.TransactionCase.test_failed_verification",
            "test_update_transaction.TransactionCase.test_successful_undo",
        }
    if re.fullmatch(r"tests/test_\w+\.py", path):
        return {Path(path).stem}
    for pattern, source in AREAS.items():
        if fnmatchcase(path, source):
            return {test.stem for test in TESTS.glob(pattern)}
    if re.fullmatch(r"src/gzlite/\w+\.py", path):
        name = f"test_{Path(path).stem}"
        if (TESTS / f"{name}.py").is_file():
            return {name}
    return SMOKE


def test_arguments(paths: list[str]) -> list[str]:
    """Combine the affected suites and deduplicate individually selected cases."""
    selected = set().union(*(_owners(path) for path in paths)) if paths else SMOKE
    return sorted(
        name for name in selected if "." not in name or name.split(".")[0] not in selected
    )


def _run_full() -> int:
    jobs = str(min(4, os.process_cpu_count() or 1))
    result = subprocess.run(
        [sys.executable, "-m", "unittest_parallel", "-s", str(TESTS), "-j", jobs, "--buffer"],
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    print(result.stderr, end="", file=sys.stderr)
    if result.returncode:
        return result.returncode if result.returncode > 0 else 1
    if not re.search(r"^Ran [1-9][0-9]* tests? in ", result.stderr, re.MULTILINE):
        print("Full test discovery ran no tests", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    from gzlite.verification_settings import verify_settings_project

    if verify_settings_project(ROOT):
        raise SystemExit(1)
    if sys.argv[1:] == ["--full"] or os.environ.get("GZLITE_FULL_TESTS") == "1":
        raise SystemExit(_run_full())
    if sys.argv[1:] == ["--stdin0"]:
        # Keep Git paths separate from runner options, even for a file named --full.
        paths = os.fsdecode(sys.stdin.buffer.read()).split("\0")[:-1]
    else:
        paths = [path.replace("\\", "/") for path in sys.argv[1:]]
    arguments = test_arguments(paths)
    sys.path.insert(0, str(TESTS))
    print("unittest selection:", " ".join(arguments), flush=True)
    unittest.main(module=None, argv=["unittest", *arguments])
