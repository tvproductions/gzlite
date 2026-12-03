"""Tracked Git cutover proof rejects later historical releases."""

import subprocess
import tempfile
import unittest
from pathlib import Path

from gzlite.records.history import verify_cutover
from gzlite.records.project import PROFILE, SIDECARS, open_project
from gzlite.records.schema import empty_sidecars, json_bytes, parse_sidecars, read_json
from gzlite.records.views import render_views


class RecordHistoryTests(unittest.TestCase):
    def test_later_history_with_real_sources_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            subprocess.run(["git", "init", "-q", "-b", "main", str(root)], check=True)
            (root / PROFILE).parent.mkdir()
            (root / PROFILE).write_bytes(b'{"schema_version":1,"profile":"lite"}')
            project = open_project(root)
            files = empty_sidecars("finch")
            snapshot = parse_sidecars(files)
            for path, raw in {**files, **render_views(snapshot, {})}.items():
                (root / path).parent.mkdir(exist_ok=True, parents=True)
                (root / path).write_bytes(raw)
            project.git("add", ".")
            project.git(
                "-c",
                "user.name=Finch",
                "-c",
                "user.email=finch@example.invalid",
                "commit",
                "-qm",
                "Initialize",
            )
            commit = project.git("rev-parse", "HEAD").stdout.decode().strip()
            ref = {
                "locator": "CHANGELOG.md",
                "revision": f"git-commit:{commit}",
                "record_id": "bytes:0-12",
                "availability": "available",
            }
            path = SIDECARS["releases"]
            data = read_json(files[path])
            data["records"].append(
                {
                    "id": "V-LATE",
                    "type": "release",
                    "version": "0.1.0",
                    "baseline": None,
                    "state": "published",
                    "impact": None,
                    "rationale": None,
                    "members": [],
                    "gates": [],
                    "publication": None,
                    "history": {"source": ref, "publication": ref, "position": 1},
                }
            )
            files[path] = json_bytes(data)
            with self.assertRaisesRegex(ValueError, "historical release eligibility"):
                verify_cutover(project, parse_sidecars(files), "refs/heads/main")
