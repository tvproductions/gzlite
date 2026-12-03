"""Planning checks the exact input and writes inspection copies only."""

import tempfile
import unittest
from pathlib import Path

from gzlite.records.plans import build_plan, recheck_plan, write_preview
from gzlite.records.project import MANAGED, PROFILE, open_project


class RecordPlansTests(unittest.TestCase):
    def test_archive_redirect_refuses_downgrade_before_following_it(self):
        from http.client import HTTPMessage
        from io import BytesIO
        from urllib.request import Request

        from gzlite.records.transfer import ArchiveRedirects

        handler = ArchiveRedirects()
        request = Request("https://archive.example.invalid/old")
        with self.assertRaisesRegex(ValueError, "invalid HTTPS archive source"):
            handler.redirect_request(
                request,
                BytesIO(),
                302,
                "Found",
                HTTPMessage(),
                "http://archive.example.invalid/new",
            )

    def test_plan_binds_original_bytes_and_does_not_write_live_records(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary).resolve()
            root = parent / "finch"
            root.mkdir()
            import subprocess

            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / PROFILE).parent.mkdir()
            (root / PROFILE).write_bytes(b'{"schema_version":1,"profile":"lite"}')
            project = open_project(root)
            plan = build_plan(project, "finch", None, None)
            self.assertIsNotNone(plan)
            assert plan is not None
            output = parent / "plan.json"
            inspection = parent / "inspection"
            digest = write_preview(plan, output, inspection)
            self.assertEqual(set(plan.candidate), set(MANAGED))
            self.assertEqual(
                (inspection / "CHANGELOG.md").read_bytes(), plan.candidate[Path("CHANGELOG.md")]
            )
            self.assertFalse((root / "CHANGELOG.md").exists())
            self.assertEqual(recheck_plan(project, output, digest).candidate, plan.candidate)
            (root / "CHANGELOG.md").write_text("# Independently edited")
            with self.assertRaisesRegex(ValueError, "STALE"):
                recheck_plan(project, output, digest)
            self.assertEqual((root / "CHANGELOG.md").read_text(), "# Independently edited")

    def test_incomplete_github_relationship_fails_closed(self):
        from unittest.mock import patch

        from gzlite.records.project import RecordsProject
        from gzlite.records.transfer import _relations

        project = RecordsProject(Path.cwd(), Path.cwd())
        with (
            patch("gzlite.records.transfer._gh", return_value=[[{"number": 12}]]),
            self.assertRaisesRegex(ValueError, "incomplete relationship identity"),
        ):
            _relations(project, "repos/fixture/finch/issues/15/dependencies/blocked_by")

    def test_issue_mapping_requires_durable_backlog_origin(self):
        from gzlite.records.project import SIDECARS
        from gzlite.records.schema import empty_sidecars, json_bytes, parse_sidecars, read_json
        from gzlite.records.transfer import validate_transfer

        files = empty_sidecars("finch")
        issue = dict(
            locator="https://github.com/fixture/finch/issues/12",
            revision="sha256:" + "1" * 64,
            record_id="invented-node",
            availability="available",
        )
        path = SIDECARS["backlog"]
        envelope = read_json(files[path])
        row = dict(
            id="B-FIX",
            type="work-item",
            title="Fix export",
            objective="Keep rows",
            kind="outcome",
            in_scope=["CSV"],
            out_of_scope=[],
            criteria=[dict(id="C-ROW", statement="A row survives")],
            coverage=[],
            parent=None,
            depends_on=[],
            priority="normal",
            state="backlog",
            lifecycle_evidence=[],
            block=None,
            closure_reason=None,
            origins=[],
        )
        envelope["records"].append(row)
        files[path] = json_bytes(envelope)
        transfer = {
            "format": "gzlite-records-transfer/v1",
            "changelog": None,
            "mappings": [
                {
                    "source": issue,
                    "source_fields": ["title"],
                    "destination": {"namespace": "finch", "id": "B-FIX"},
                    "destination_fields": ["/title"],
                    "disposition": "Mark issue title historical",
                }
            ],
        }
        with self.assertRaisesRegex(ValueError, "missing its pinned issue origin"):
            validate_transfer(transfer, parse_sidecars(files))
        row["origins"] = [issue]
        files[path] = json_bytes(envelope)
        validate_transfer(transfer, parse_sidecars(files))

    def test_seeded_authority_needs_current_pinned_bytes(self):
        from gzlite.records.project import SIDECARS
        from gzlite.records.schema import empty_sidecars, json_bytes, read_json
        from gzlite.records.views import sha

        with tempfile.TemporaryDirectory() as temporary:
            import subprocess

            parent = Path(temporary).resolve()
            root = parent / "finch"
            root.mkdir()
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / PROFILE).parent.mkdir()
            (root / PROFILE).write_bytes(b'{"schema_version":1,"profile":"lite"}')
            (root / "requirement.txt").write_bytes(b"Changed requirement")
            project = open_project(root)
            seed = parent / "seed"
            seed.mkdir()
            files = empty_sidecars("finch")
            path = SIDECARS["requirements"]
            document = read_json(files[path])
            document["records"].append(
                {
                    "id": "R-FIX",
                    "type": "requirement",
                    "title": "Export",
                    "statement": "Keep rows",
                    "authority": dict(
                        locator="requirement.txt",
                        revision="sha256:" + sha(b"Reviewed requirement"),
                        availability="available",
                        record_id=None,
                    ),
                    "approvals": [],
                    "constraints": [],
                    "criteria": [dict(id="C-ROWS", statement="Keep each row")],
                }
            )
            files[path] = json_bytes(document)
            for path, raw in files.items():
                (seed / path.name).write_bytes(raw)
            with self.assertRaisesRegex(ValueError, "STALE source requirement.txt"):
                build_plan(project, "finch", seed, None)
            self.assertFalse(any(raw is not None for raw in project.read_files().values()))
