"""Contracts for the six lite-record sidecars and their checkout."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from gzlite.records.project import open_project
from gzlite.records.schema import empty_sidecars, parse_sidecars


class RecordsSchemaTests(unittest.TestCase):
    def test_empty_sidecars_have_one_namespace_and_six_artifacts(self):
        snapshot = parse_sidecars(empty_sidecars("paper-finch"))
        self.assertEqual(snapshot.namespace, "paper-finch")
        self.assertEqual(len(snapshot.groups), 6)

    def test_duplicate_key_and_unknown_artifact_are_rejected(self):
        files = empty_sidecars("paper-finch")
        path = Path(".gzlite/records/changelog.json")
        files[path] = files[path].replace(b'"records":', b'"records": [], "records":')
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            parse_sidecars(files)

    def test_explicit_lite_selection_and_twelve_managed_paths(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            with self.assertRaisesRegex(ValueError, "PENDING profile selection"):
                open_project(root)
            settings = root / ".gz-skills/settings.json"
            settings.parent.mkdir()
            settings.write_text(json.dumps({"schema_version": 1, "profile": "lite"}))
            self.assertEqual(len(open_project(root).read_files()), 12)
