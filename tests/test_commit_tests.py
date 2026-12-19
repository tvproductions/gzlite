"""Keep the local shortcut narrow and full discovery available."""

import unittest

from tools.commit_tests import pattern, test_arguments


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

    def test_runtime_or_shared_changes_keep_full_discovery(self):
        full = ["discover", "-s", "tests", "-p", "test*.py"]
        for path in ("pyproject.toml", "src/gzlite/cli.py", ".pre-commit-config.yaml"):
            with self.subTest(path=path):
                self.assertEqual(test_arguments(["uv.lock", path]), full)
        self.assertEqual(test_arguments([]), full)

    def test_one_area(self):
        self.assertEqual(pattern(["tests/test_records_views.py"]), "test_records_views.py")
        self.assertEqual(pattern(["src/gzlite/catalog.py"]), "test_catalog.py")
        self.assertEqual(
            pattern(["src/gzlite/records/views.py", "tests/test_records_views.py"]),
            "test_records*.py",
        )
        self.assertEqual(pattern(["tests/test_codex_candidate.py"]), "test_codex*.py")

    def test_fall_back_to_full_discovery(self):
        for paths in (
            [],
            ["src/gzlite/cli.py"],
            ["tools/commit_tests.py"],
            ["tests/fixtures_adopters.py"],
            ["src/gzlite/vendor.py", "tests/test_catalog.py"],
            ["src/gzlite/unknown.py", "tests/test_catalog.py"],
        ):
            with self.subTest(paths=paths):
                self.assertEqual(pattern(paths), "test*.py")
