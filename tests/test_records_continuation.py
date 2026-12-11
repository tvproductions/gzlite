"""Verify lite handoff and resume in separate CLI processes."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from gzlite.records.plans import build_plan
from gzlite.records.project import PROFILE, SIDECARS, open_project
from gzlite.records.schema import json_bytes, read_json
from gzlite.records.transactions import apply, from_init_plan, guard
from gzlite.records.views import region, sha

SELECT = b"<!-- gzlite: continuation prose next-step -->\r\n"
BEGIN = b"<!-- gzlite: continuation-begin next-step -->\r\n"
END = b"<!-- gzlite: continuation-end next-step -->\r\n"


class ContinuationCliTests(unittest.TestCase):
    def setUp(self):
        parent = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.root = parent / "finch"
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.root)], check=True)
        (self.root / PROFILE).parent.mkdir()
        (self.root / PROFILE).write_bytes(b'{"schema_version":1,"profile":"lite"}')
        self.project = open_project(self.root)
        with guard(self.project):
            plan = build_plan(self.project, "finch", None, None)
            assert plan is not None
            apply(self.project, from_init_plan(plan))
        self.work = self.root / "WORK.md"
        self.generated = self.work.read_bytes().replace(b"\n", b"\r\n")
        self.prefix = b"# Scope\r\n\r\n" + SELECT + b"\r\n## Next step\r\n" + BEGIN
        self.suffix = END + b"\r\nKeep this note.\r\n\r\n" + self.generated
        self.work.write_bytes(self.prefix + b"Read the draft.\r\n" + self.suffix)
        self.checkpoint = self.root / "docs/handoffs/2026-12-11-checkpoint.md"
        self.checkpoint.parent.mkdir(parents=True)
        self.checkpoint.write_bytes(b"An older checkpoint.\n")
        self.project.git("add", ".")
        self.commit("Initialize the reading project")
        self.message = parent / "next.md"
        self.message.write_text("Review the reading list\n", encoding="utf-8")

    def commit(self, message, *options):
        self.project.git(
            "-c",
            "user.name=Finch",
            "-c",
            "user.email=finch@example.invalid",
            "commit",
            "-qm",
            message,
            *options,
        )

    def command(self, action, *args):
        return subprocess.run(
            [sys.executable, "-m", "gzlite", "records", action, "--project", str(self.root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    def report(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def handoff(self, observed):
        return self.command(
            "handoff",
            "--expect-target",
            observed["target"],
            "--expect-revision",
            observed["revision"],
            "--message-file",
            str(self.message),
        )

    def test_prose_round_trip_preserves_surrounding_bytes(self):
        refs = self.project.git("show-ref").stdout
        index = self.project.git("ls-files", "--stage").stdout
        sidecars = {path: (self.root / path).read_bytes() for path in SIDECARS.values()}
        first = self.report(self.command("resume"))
        self.assertEqual(first["target"], "prose:next-step")
        self.assertEqual(first["source"], "WORK.md")
        self.assertEqual(first["continuation"], "Read the draft.\n")
        self.assertIsNone(first["saved_git"])
        saved = self.report(self.handoff(first))
        self.assertEqual(self.report(self.command("resume")), saved)
        self.assertEqual(saved["target"], first["target"])
        self.assertNotEqual(saved["revision"], first["revision"])
        self.assertEqual(saved["continuation"], "Review the reading list\n")
        self.assertEqual(saved["saved_git"], first["current_git"])
        self.assertIs(saved["git_drift"], False)
        raw = self.work.read_bytes()
        self.assertTrue(raw.startswith(self.prefix), raw)
        self.assertTrue(raw.endswith(self.suffix), raw)
        self.assertIn(b"Review the reading list\r\n", raw)
        self.assertEqual(self.checkpoint.read_bytes(), b"An older checkpoint.\n")
        self.assertEqual(self.project.git("show-ref").stdout, refs)
        self.assertEqual(self.project.git("ls-files", "--stage").stdout, index)
        self.assertEqual(
            {path: (self.root / path).read_bytes() for path in SIDECARS.values()}, sidecars
        )

    def test_invalid_selection_does_not_fall_back(self):
        original = self.work.read_bytes()
        variants = {
            "missing": original.replace(SELECT, b""),
            "repeated": original.replace(SELECT, SELECT + SELECT),
            "inside generated view": original.removesuffix(self.generated).replace(SELECT, b"")
            + region("work", SELECT.replace(b"\r\n", b"\n") + b"No records yet.\n"),
            "repeated target marker": original.replace(BEGIN, BEGIN + BEGIN),
            "split region": SELECT + BEGIN + self.generated + END,
        }
        for label, raw in variants.items():
            with self.subTest(label=label):
                self.work.write_bytes(raw)
                starting = self.project.read_files()
                result = self.command("resume")
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertIn("records blocked", result.stderr)
                self.assertEqual(self.project.read_files(), starting)
                self.assertEqual(self.checkpoint.read_bytes(), b"An older checkpoint.\n")

    def test_invalid_message_preserves_the_live_note(self):
        observed = self.report(self.command("resume"))
        starting = self.project.read_files()
        for raw in (b" \n", END, b"Keep\x00out\n", b"<!-- /gzlite:records:v1 work -->\n"):
            with self.subTest(raw=raw):
                self.message.write_bytes(raw)
                result = self.handoff(observed)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(self.project.read_files(), starting)

    def test_fenced_examples_cannot_select_or_replace_prose(self):
        original = self.work.read_bytes()
        examples = (
            b"````markdown\r\n"
            + SELECT
            + BEGIN
            + b"Keep this example.\r\n"
            + END
            + b"```\r\n"
            + SELECT
            + b"````\r\n"
            + b"~~~markdown\r\n"
            + SELECT
            + BEGIN
            + b"Keep this example too.\r\n"
            + END
            + b"~~~\r\n"
        )
        self.work.write_bytes(examples + self.generated)
        result = self.command("resume")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("missing or ambiguous continuation selector", result.stderr)
        self.work.write_bytes(examples + original)
        observed = self.report(self.command("resume"))
        saved = self.report(self.handoff(observed))
        self.assertEqual(saved["continuation"], "Review the reading list\n")
        self.assertTrue(self.work.read_bytes().startswith(examples))

    def test_resume_detects_branch_names_with_trailing_unicode_space(self):
        self.project.git("checkout", "-qb", "review")
        saved = self.report(self.handoff(self.report(self.command("resume"))))
        self.project.git("checkout", "-qb", "review\u00a0")
        resumed = self.report(self.command("resume"))
        self.assertEqual(resumed["current_git"]["commit"], saved["saved_git"]["commit"])
        self.assertEqual(resumed["current_git"]["branch"], "review\u00a0")
        self.assertIs(resumed["git_drift"], True)

    def test_stale_writer_leaves_first_save_intact(self):
        first = self.report(self.command("resume"))
        second = self.report(self.command("resume"))
        self.report(self.handoff(first))
        for direct_edit in (False, True):
            with self.subTest(direct_edit=direct_edit):
                if direct_edit:
                    second = self.report(self.command("resume"))
                    self.work.write_bytes(self.work.read_bytes() + b"Independent note.\r\n")
                starting = self.project.read_files()
                self.message.write_bytes(b"A stale update.\n")
                result = self.handoff(second)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("STALE continuation target or revision", result.stderr)
                self.assertEqual(self.project.read_files(), starting)
                self.assertFalse((self.project.admin / "gzlite-records/active").exists())

    def test_resume_reports_git_drift_without_writing(self):
        saved = self.report(self.handoff(self.report(self.command("resume"))))
        starting = self.project.read_files()
        self.project.git("checkout", "-qb", "review")
        branch = self.report(self.command("resume"))
        self.assertEqual(branch["current_git"]["branch"], "review")
        self.assertEqual(branch["current_git"]["commit"], saved["saved_git"]["commit"])
        self.assertIs(branch["git_drift"], True)
        self.project.git("checkout", "-q", "main")
        self.commit("Advance the main branch", "--allow-empty")
        committed = self.report(self.command("resume"))
        self.assertEqual(committed["current_git"]["branch"], "main")
        self.assertNotEqual(committed["current_git"]["commit"], saved["saved_git"]["commit"])
        self.assertIs(committed["git_drift"], True)
        self.project.git("checkout", "-q", "--detach")
        detached = self.report(self.command("resume"))
        self.assertIsNone(detached["current_git"]["branch"])
        self.project.git("symbolic-ref", "HEAD", "refs/heads/unborn")
        unborn = self.report(self.command("resume"))
        self.assertEqual(unborn["current_git"], {"branch": "unborn", "commit": None})
        self.assertEqual(unborn["revision"], saved["revision"])
        self.assertEqual(self.project.read_files(), starting)

    def select_execution(self):
        authority = b"Approved reading plan.\n"
        (self.root / "plan.md").write_bytes(authority)
        source = dict(
            locator="plan.md",
            revision=f"sha256:{sha(authority)}",
            record_id=None,
            availability="available",
        )
        backlog = self.root / SIDECARS["backlog"]
        work = self.root / SIDECARS["work"]
        outcomes = read_json(backlog.read_bytes())
        executions = read_json(work.read_bytes())
        for identifier in ("READ", "INDEX"):
            outcome = f"W-{identifier}"
            outcomes["records"].append(
                dict(
                    id=outcome,
                    type="work-item",
                    title=identifier,
                    objective="Read a draft",
                    kind="outcome",
                    in_scope=["Read"],
                    out_of_scope=[],
                    criteria=[dict(id="C-CHECK", statement="Check the draft")],
                    coverage=[],
                    parent=None,
                    depends_on=[],
                    priority="normal",
                    state="backlog",
                    lifecycle_evidence=[],
                    block=None,
                    closure_reason=None,
                    origins=[],
                ),
            )
            executions["records"].append(
                dict(
                    id=f"E-{identifier}",
                    type="execution",
                    outcome=dict(namespace="finch", id=outcome),
                    plan=source,
                    approval=source,
                    tasks=[dict(id="T-REVIEW", statement="Review", state="pending")],
                    blockers=[],
                    evidence=[],
                    continuation=f"Continue {identifier.lower()}.",
                ),
            )
        backlog.write_bytes(json_bytes(outcomes))
        work.write_bytes(json_bytes(executions))
        self.work.write_bytes(
            self.work.read_bytes().replace(
                SELECT, b"<!-- gzlite: continuation execution E-READ -->\r\n"
            )
        )
        rendered = self.command("render", "--apply")
        self.assertEqual(rendered.returncode, 0, rendered.stderr)
        return work, executions

    def test_execution_round_trip_updates_source_and_view(self):
        sidecar, before = self.select_execution()
        observed = self.report(self.command("resume"))
        self.assertEqual(observed["target"], "execution:E-READ")
        self.assertEqual(observed["source"], ".gzlite/records/work.json")
        self.assertEqual(observed["continuation"], "Continue read.")
        message = "Review the reading list\nSee [the plan](plan.md) for Café Finch.\n"
        self.message.write_text(message, encoding="utf-8")
        saved = self.report(self.handoff(observed))
        self.assertEqual(self.report(self.command("resume")), saved)
        self.assertNotEqual(saved["revision"], observed["revision"])
        self.assertEqual(saved["continuation"], message)
        updated = read_json(sidecar.read_bytes())
        self.assertEqual(updated["records"][1:], before["records"][1:])
        self.assertEqual(
            {**updated["records"][0], "continuation": "Continue read."}, before["records"][0]
        )
        raw = self.work.read_bytes()
        self.assertIn(b"Review the reading list", raw)
        self.assertIn(b"the plan", raw)
        self.assertNotIn(b"continuation-v1", raw)
        checked = self.command("check")
        self.assertEqual(checked.returncode, 0, checked.stderr)

        self.work.write_bytes(raw.replace(b"Review the reading list", b"Unauthorized edit"))
        starting = self.project.read_files()
        result = self.handoff(saved)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("EDITED GENERATED REGION", result.stderr)
        self.assertEqual(self.project.read_files(), starting)
        self.work.write_bytes(raw)
        updated["records"][0]["continuation"] = "Independent sidecar update."
        sidecar.write_bytes(json_bytes(updated))
        starting = self.project.read_files()
        result = self.handoff(saved)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("STALE VIEW WORK.md", result.stderr)
        self.assertEqual(self.project.read_files(), starting)

    def test_interrupted_continuation_save_is_recoverable(self):
        self.select_execution()
        observed = self.report(self.command("resume"))
        starting = self.project.read_files()
        program = """
import os
import runpy
from gzlite.records import transactions

replace = transactions._replace
def interrupt(*args):
    replace(*args)
    os._exit(73)

transactions._replace = interrupt
runpy.run_module('gzlite', run_name='__main__')
"""
        child = subprocess.run(
            [
                sys.executable,
                "-c",
                program,
                "records",
                "handoff",
                "--project",
                str(self.root),
                "--expect-target",
                observed["target"],
                "--expect-revision",
                observed["revision"],
                "--message-file",
                str(self.message),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(child.returncode, 73, child.stderr)
        self.assertNotEqual(self.project.read_files(), starting)
        result = self.command("resume")
        self.assertIn("PENDING records transaction", result.stderr)
        self.assertEqual(result.returncode, 1)
        recovery = self.command("recover")
        self.assertEqual(recovery.returncode, 0, recovery.stderr)
        self.assertIn("RECOVERY mixed", recovery.stdout)
        digest = next(
            line.removeprefix("PLAN    ")
            for line in recovery.stdout.splitlines()
            if line.startswith("PLAN    ")
        )
        recovered = self.command("recover", "--apply", "--expect-sha256", digest)
        self.assertEqual(recovered.returncode, 0, recovered.stderr)
        self.assertEqual(self.project.read_files(), starting)
        saved = self.report(self.handoff(observed))
        self.assertEqual(self.report(self.command("resume")), saved)
