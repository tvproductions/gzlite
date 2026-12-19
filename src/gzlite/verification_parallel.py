"""Use unittest-parallel's discovery and runner hooks for adopter suites."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from typing import Any, cast
from uuid import uuid4

from gzlite.verification_unittest import (
    OwnedSuite,
    OwningResult,
    count_owned_successes,
    discover_owned,
    module_suites,
)

_REPORTS = "GZLITE_VERIFICATION_REPORTS"


class _OwnedBatch(unittest.TestCase):
    """Carry a fixture-preserving suite through unittest-parallel's process boundary."""

    def __init__(self, number: int, batch: OwnedSuite):
        super().__init__("runTest")
        self.number = number
        self.suite, self.collected = batch

    def runTest(self) -> None:
        self.fail("owned batches must use the adopter runner")


def load_tests(loader, suite, pattern):
    """Discovery hook in the isolated project interpreter."""
    folder = Path(os.environ[_REPORTS])
    request = json.loads((folder / "request.json").read_text(encoding="utf-8"))
    batches = module_suites(discover_owned(request))
    (folder / "batch-count").write_text(str(len(batches)), encoding="utf-8")
    # The class-level scheduler sees one leaf per batch. Each batch still runs
    # its original module and class fixtures together inside the worker.
    return unittest.TestSuite(
        unittest.TestSuite([_OwnedBatch(number, batch)]) for number, batch in enumerate(batches)
    )


class OwningParallelRunner(unittest.TextTestRunner):
    """Record worker successes after verifying ownership of executed cases."""

    def run(self, test):
        batches = tuple(test)
        if len(batches) != 1 or not isinstance(batches[0], _OwnedBatch):
            # unittest represents discovery failures as test cases of its own.
            return super().run(test)
        batch = batches[0]
        result = cast("OwningResult", super().run(batch.suite))
        if result.wasSuccessful():
            successes = count_owned_successes(batch.collected, result)
            folder = Path(os.environ[_REPORTS])
            (folder / f"{batch.number}.count").write_text(str(successes), encoding="utf-8")
        return result


def run_parallel(root: Path, command: list[str], request: dict[str, Any], folder: Path) -> int:
    """Run one full discovery and require a verified result from every worker batch."""
    bridge = folder / f"test_gzlite_{uuid4().hex}.py"
    bridge.write_text("from gzlite.verification_parallel import load_tests\n", encoding="utf-8")
    (folder / "request.json").write_text(json.dumps(request), encoding="utf-8")
    jobs = str(min(4, os.process_cpu_count() or 1))
    result = subprocess.run(
        [
            *command,
            "-m",
            "unittest_parallel",
            "-s",
            str(folder),
            "-p",
            bridge.name,
            "--level=class",
            "-j",
            jobs,
            "-q",
            "--buffer",
            "--runner=gzlite.verification_parallel.OwningParallelRunner",
            "--result=gzlite.verification_unittest.OwningResult",
        ],
        cwd=root,
        env=os.environ | {_REPORTS: str(folder)},
        check=False,
    )
    if result.returncode:
        return 1
    batches = int((folder / "batch-count").read_text(encoding="utf-8"))
    successes = sum(
        int((folder / f"{num}.count").read_text(encoding="utf-8")) for num in range(batches)
    )
    if not successes:
        print("verification blocked: no successful adopter test was recorded", file=sys.stderr)
        return 1
    print(f"behavior PASS; {successes} successful adopter test(s)")
    return 0
