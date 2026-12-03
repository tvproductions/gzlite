"""A reached interruption rolls back exact known records bytes."""

import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gzlite.records.plans import build_plan
from gzlite.records.project import PROFILE, open_project
from gzlite.records.transactions import apply, from_init_plan, guard, inspect_recovery, recover


class RecordsTransactionTests(unittest.TestCase):
    def test_interrupted_write_recovers_the_starting_state(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / PROFILE).parent.mkdir()
            (root / PROFILE).write_bytes(b'{"schema_version":1,"profile":"lite"}')
            project = open_project(root)
            plan = build_plan(project, "finch", None, None)
            assert plan is not None
            change = from_init_plan(plan)
            with guard(project):
                with (
                    patch("gzlite.records.transactions._replace", side_effect=KeyboardInterrupt),
                    self.assertRaises(KeyboardInterrupt),
                ):
                    apply(project, change)
                before = inspect_recovery(project)
                self.assertEqual(before.action, "all-starting")
                self.assertEqual(recover(project, before.digest).action, "all-starting")
                self.assertEqual(project.read_files(), plan.starting)

    def test_process_exit_after_first_replacement_rolls_back(self):
        import sys

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / PROFILE).parent.mkdir()
            (root / PROFILE).write_bytes(b'{"schema_version":1,"profile":"lite"}')
            project = open_project(root)
            program = """
import os
import sys
from pathlib import Path
from gzlite.records import transactions
from gzlite.records.plans import build_plan
from gzlite.records.project import open_project
project = open_project(Path(sys.argv[1]))
plan = build_plan(project, 'finch', None, None)
original = transactions._replace
def interrupt(*args):
    original(*args)
    os._exit(73)
transactions._replace = interrupt
with transactions.guard(project):
    transactions.apply(project, transactions.from_init_plan(plan))
"""
            result = subprocess.run([sys.executable, "-c", program, str(root)])
            self.assertEqual(result.returncode, 73)
            self.assertTrue((root / "REQUIREMENTS.md").exists())
            with guard(project):
                before = inspect_recovery(project)
                self.assertEqual(before.action, "mixed")
                self.assertEqual(recover(project, before.digest).action, "mixed")
                self.assertFalse(any(raw is not None for raw in project.read_files().values()))

    def test_second_process_gets_busy(self):
        import sys

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / PROFILE).parent.mkdir()
            (root / PROFILE).write_bytes(b'{"schema_version":1,"profile":"lite"}')
            project = open_project(root)
            with guard(project):
                result = subprocess.run(
                    [sys.executable, "-m", "gzlite", "records", "check", "--project", str(root)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
            self.assertEqual(result.returncode, 1)
            self.assertIn("checkout is busy", result.stderr)
            self.assertFalse(any(raw is not None for raw in project.read_files().values()))

    def test_all_candidate_recovery_requires_intact_archive(self):
        from dataclasses import replace

        from gzlite.records.views import sha

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / PROFILE).parent.mkdir()
            (root / PROFILE).write_bytes(b'{"schema_version":1,"profile":"lite"}')
            archive = root / "archive.md"
            archive.write_bytes(b"original changelog")
            digest = sha(archive.read_bytes())
            ref = dict(
                locator="archive.md",
                revision=f"sha256:{digest}",
                record_id=None,
                availability="available",
            )
            project = open_project(root)
            plan = build_plan(project, "finch", None, None)
            assert plan is not None
            change = replace(from_init_plan(plan), archive=(ref, digest))
            with guard(project):
                with (
                    patch("gzlite.records.transactions._finish", side_effect=KeyboardInterrupt),
                    self.assertRaises(KeyboardInterrupt),
                ):
                    apply(project, change)
                self.assertEqual(project.read_files(), plan.candidate)
                archive.write_bytes(b"independent archive change")
                with self.assertRaisesRegex(ValueError, "STALE source archive.md"):
                    inspect_recovery(project)
                self.assertTrue((project.admin / "gzlite-records/active").is_dir())
                self.assertEqual(project.read_files(), plan.candidate)
                archive.write_bytes(b"original changelog")
                report = inspect_recovery(project)
                self.assertEqual(report.action, "all-candidate")
                recover(project, report.digest)
                self.assertEqual(inspect_recovery(project).action, "none")
