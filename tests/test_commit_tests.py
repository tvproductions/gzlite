"""Keep the local shortcut narrow and full discovery available."""

import subprocess
import unittest
from unittest.mock import patch

from tools.commit_tests import _run_full, test_arguments


class CommitTests(unittest.TestCase):
    def test_maintenance_diff_selects_lock_and_instruction_checks(self):
        paths = [
            "uv.lock",
            "baselines/xplane/uv.lock",
            "examples/field-workspace/uv.lock",
            "templates/AGENTS-gzlite.MD",
            "src/gzlite/resources/templates/AGENTS-gzlite.MD",
            "tools/commit_tests.py",
            "tests/test_commit_tests.py",
        ]
        selected = test_arguments(paths)
        self.assertIn("test_commit_tests", selected)
        self.assertIn("test_starter.AdoptionTests.test_new_adopter_uses_gzlite_fragment", selected)
        self.assertIn(
            "test_starter.AdoptionTests.test_wheel_resources_match_authoritative_checkout",
            selected,
        )
        self.assertIn("tools.commit_tests.LockChecks.test_publisher", selected)
        self.assertIn("tools.commit_tests.LockChecks.test_xplane", selected)
        self.assertIn("tools.commit_tests.LockChecks.test_workspace", selected)
        self.assertNotIn("tools.commit_tests.LockChecks.test_xplane", test_arguments(["uv.lock"]))

    def test_mixed_commit_selects_each_owner_once(self):
        self.assertEqual(
            test_arguments(
                ["src/gzlite/vendor.py", "src/gzlite/catalog.py", "tests/test_catalog.py"]
            ),
            ["test_catalog", "test_vendor"],
        )

    def test_shared_input_adds_smoke_without_displacing_an_owner(self):
        selected = test_arguments(["uv.lock", "src/gzlite/unknown.py", "tests/test_vendor.py"])
        self.assertEqual(
            selected,
            [
                "test_catalog",
                "test_commit_tests",
                "test_vendor",
                "tools.commit_tests.LockChecks.test_publisher",
            ],
        )

    def test_no_paths_runs_smoke(self):
        self.assertEqual(test_arguments([]), ["test_catalog", "test_commit_tests"])

    def test_deleted_test_in_push_keeps_smoke_and_surviving_owners(self):
        self.assertEqual(
            test_arguments(["tests/test_removed.py", "tests/test_vendor.py"]),
            ["test_catalog", "test_commit_tests", "test_vendor"],
        )

    def test_package_consumer_and_direct_test_are_deduplicated(self):
        selected = test_arguments(["src/gzlite/verification_yaml.py", "tests/test_verification.py"])
        self.assertIn("test_verification", selected)
        self.assertIn("test_verification_unittest", selected)
        self.assertEqual(selected.count("test_verification"), 1)

    def test_recovery_matrix_stays_in_integration(self):
        self.assertEqual(
            test_arguments(
                ["src/gzlite/update_transaction.py", "tests/test_update_transaction.py"]
            ),
            [
                "test_update_transaction.TransactionCase.test_failed_verification",
                "test_update_transaction.TransactionCase.test_successful_undo",
            ],
        )

    def test_parallel_full_run_rejects_success_without_tests(self):
        result = subprocess.CompletedProcess([], 0, stderr="Ran 0 tests in 0.01s\n\nOK\n")
        with (
            patch("tools.commit_tests.subprocess.run", return_value=result),
            patch("tools.commit_tests.sys.stderr"),
        ):
            self.assertEqual(_run_full(), 1)
