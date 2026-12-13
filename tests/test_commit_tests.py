"""Keep the local shortcut narrow and full discovery available."""

import unittest

from tools.commit_tests import pattern


class CommitTests(unittest.TestCase):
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
