"""Exercise the read-only adoption gate in disposable Git projects."""

import io
import json
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any

from gzlite.cli import main
from gzlite.records.project import PROFILE, SIDECARS, RecordsProject
from gzlite.records.schema import empty_sidecars, json_bytes, parse_sidecars
from gzlite.records.views import render_views


class AdoptionReviewTests(unittest.TestCase):
    def setUp(self):
        self.parent = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.root = self.parent / "finch"
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.root)], check=True)
        self.project = RecordsProject(self.root, self.root / ".git")
        self.git = self.project.git
        self.profile = self.root / PROFILE
        self.profile.parent.mkdir()
        self.record = self.root / "review.md"
        self.review: dict[str, Any] = {
            "inventory": [{"source": "scope.md", "owner": "editor", "disposition": "retain"}],
            "outcome": "W-READ",
            "criterion": "C-READ",
            "requirement": "R-READ",
            "release": "V-FIRST",
            "decision": None,
        }

    def commit(self, message="Record review"):
        self.git("add", ".")
        self.git(
            "-c",
            "user.name=Finch",
            "-c",
            "user.email=finch@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "-qm",
            message,
        )
        return self.git("rev-parse", "HEAD").stdout.decode().strip()

    def save(self):
        self.record.write_text(
            "Local review\n```gzlite-adoption\n" + json.dumps(self.review) + "\n```\n",
            encoding="utf-8",
        )
        return self.commit()

    def check(self, expected, *options):
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(
                [
                    "adoption",
                    "check",
                    "--project",
                    str(self.root),
                    "--review",
                    "review.md",
                    *options,
                ]
            )
        self.assertEqual(code, expected, output.getvalue())
        return output.getvalue()

    def test_adoption_requires_a_verified_owner(self):
        for profile, gap in ((None, "profile"), ("heavy", "Heavy"), ("lite", "review.md")):
            self.profile.write_text(json.dumps(dict(schema_version=1, profile=profile)))
            self.assertIn(gap, self.check(1))
        (self.root / "scope.md").write_text("A only")
        self.review["inventory"][0]["disposition"] = "disputed"
        self.save()
        self.assertIn("editor", self.check(1))
        self.review["inventory"][0]["disposition"] = "retain"
        files = empty_sidecars("finch")
        for path, raw in {**files, **render_views(parse_sidecars(files), {})}.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_bytes(raw)
        self.save()
        self.assertIn("requirements", self.check(1))
        (self.root / "scope.md").write_text("Changed")
        before = self.git("status", "--porcelain").stdout
        self.assertIn("scope.md", self.check(1))
        self.assertEqual(before, self.git("status", "--porcelain").stdout)

    def example(self):
        from gzlite.records.views import sha

        self.profile.write_text(json.dumps(dict(schema_version=1, profile="lite")))

        def ref(key):
            return dict(namespace="finch", id=key)

        def source(name):
            path = self.root / name
            return dict(
                locator=name,
                revision=f"sha256:{sha(path.read_bytes())}",
                record_id=None,
                availability="available",
            )

        (self.root / "prd-1.0.0.md").write_text("# Reading 1.0.0\nC-READ Read a draft")
        (self.root / "scope.md").write_text("Approve R-READ C-READ W-READ for V-FIRST")
        (self.root / "proof.md").write_text("Draft opened")
        self.landed = self.commit("Enable draft reading")
        approval = source("scope.md")
        proof = source("proof.md")
        requirement = dict(
            id="R-READ",
            type="requirement",
            title="Read",
            statement="Read",
            authority=source("prd-1.0.0.md"),
            approvals=[approval],
            constraints=[],
            criteria=[dict(id="C-READ", statement="Read a draft")],
        )
        work = dict(
            id="W-READ",
            type="work-item",
            title="Read",
            objective="Read",
            kind="outcome",
            in_scope=["Read"],
            out_of_scope=[],
            criteria=[dict(id="C-OPEN", statement="Open")],
            coverage=[
                dict(
                    requirement=ref("R-READ"),
                    criterion_id="C-READ",
                    contribution="Open a draft",
                    integration_owner=None,
                )
            ],
            parent=None,
            depends_on=[],
            priority="normal",
            state="backlog",
            lifecycle_evidence=[],
            block=None,
            closure_reason=None,
            origins=[],
        )
        self.groups: dict[str, list[dict[str, Any]]] = dict(
            requirements=[requirement],
            backlog=[work, dict(work, id="W-INDEX", title="Index", coverage=[])],
            roadmap=[
                dict(
                    id="M-FIRST",
                    type="milestone",
                    title="Read",
                    capability="Read",
                    outcomes=[ref("W-READ"), ref("W-INDEX")],
                    forecast=ref("V-FIRST"),
                    deferrals=[],
                )
            ],
            work=[
                dict(
                    id="E-READ",
                    type="execution",
                    outcome=ref("W-READ"),
                    plan=approval,
                    approval=approval,
                    tasks=[dict(id="T-READ", statement="Read", state="done")],
                    blockers=[],
                    evidence=[proof],
                    continuation="Review scope for indexing.",
                )
            ],
            releases=[
                dict(
                    id="V-FIRST",
                    type="release",
                    version="0.1.0",
                    baseline=None,
                    state="selected",
                    impact="minor",
                    rationale="First draft support",
                    members=[ref("W-READ")],
                    gates=[
                        dict(
                            id="G-READ",
                            statement="Read",
                            verdict="SATISFIED",
                            inputs=[proof],
                            evaluation=proof,
                        )
                    ],
                    publication=None,
                    history=None,
                )
            ],
            changelog=[],
        )
        self.render()
        return self.save()

    def render(self):
        files = empty_sidecars("finch")
        for group, rows in self.groups.items():
            file = SIDECARS[group]
            files[file] = json_bytes(dict(json.loads(files[file]), records=rows))
        views = render_views(parse_sidecars(files), {})
        views[Path("WORK.md")] = (
            b"<!-- gzlite: continuation execution E-READ -->\n" + views[Path("WORK.md")]
        )
        for path, raw in {**files, **views}.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_bytes(raw)

    def test_selected_and_shipped_outcomes(self):
        self.example()
        self.assertIn("Ready for review", self.check(2))
        self.review["criterion"] = "C-OTHER"
        self.save()
        self.assertIn("C-OTHER", self.check(1))
        self.review["criterion"] = "C-READ"
        self.git("tag", "v0.1.0", self.landed)
        approval = self.groups["work"][0]["approval"]
        tag = {**approval, "locator": "scope.md", "revision": "git-commit:" + self.landed}
        release = self.groups["releases"][0]
        release.update(
            state="published", publication=dict(approval=approval, tag=tag, channels=[approval])
        )
        self.groups["roadmap"][0]["forecast"] = None
        change: dict[str, Any] = dict(
            type="change-entry",
            id="X-READ",
            category="added",
            summary="Read drafts",
            release=dict(namespace="finch", id="V-FIRST"),
            position=1,
            work=[dict(namespace="finch", id="W-INDEX")],
            evidence=[tag],
            origin=None,
        )
        self.groups["changelog"].append(change)
        self.render()
        self.save()
        self.assertIn("W-INDEX", self.check(1))
        change["work"][0]["id"] = "W-READ"
        self.render()
        self.save()
        self.assertIn("v0.1.0", self.check(2))
        self.git("tag", "-d", "v0.1.0")
        self.assertIn("v0.1.0", self.check(1))

    def test_acceptance_follows_the_reviewed_revision(self):
        from unittest.mock import patch

        reviewed = self.example()
        self.assertIn("Ready for review", self.check(2))
        self.review["decision"] = dict(
            status="accepted", revision=reviewed, inventory_confirmed=True, maintainer="editor"
        )
        self.save()
        self.assertIn("Ready for review", self.check(2))
        signers = self.parent / "trusted"
        signers.write_text("Unverified")
        options = ["--allowed-signers", str(signers)]
        self.assertIn("Ready for review", self.check(2, *options))
        with patch("gzlite.adoption_review.verified_maintainer", return_value="editor"):
            self.assertIn("Accepted", self.check(0, *options))
            self.review["decision"]["inventory_confirmed"] = False
            self.save()
            self.assertIn("inventory", self.check(1, *options))
            self.review["decision"]["inventory_confirmed"] = True
            self.review["inventory"][0]["owner"] = "another team"
            self.save()
            self.assertIn("revision", self.check(1, *options))
            (self.root / "proof.md").write_text("New work")
            self.assertIn("proof.md", self.check(1, *options))

    def test_reconcile_existing_authorities(self):
        from unittest.mock import patch

        from gzlite.records import transactions
        from gzlite.records.plans import build_plan, recheck_plan, write_preview
        from gzlite.records.project import open_project

        self.profile.write_text(json.dumps(dict(schema_version=1, profile="lite")))
        owner = self.root / "ROADMAP.md"
        owner.write_bytes(b"# Tracker\nPreserve the old decision.\n")
        project = open_project(self.root)
        initial = build_plan(project, "finch", None, None)
        assert initial
        draft = self.parent / "preview.json"
        digest = write_preview(initial, draft, self.parent / "inspect")
        owner.write_bytes(b"# Tracker\nKeep indexing open.\n")
        with self.assertRaisesRegex(ValueError, "STALE"):
            recheck_plan(project, draft, digest)
        revised = build_plan(project, "finch", None, None)
        assert revised
        start = project.read_files()
        replace = transactions._replace

        def stop(root, path, *rest):
            replace(root, path, *rest)
            raise KeyboardInterrupt

        with transactions.guard(project):
            with (
                patch.object(transactions, "_replace", side_effect=stop),
                self.assertRaises(KeyboardInterrupt),
            ):
                transactions.apply(project, transactions.from_init_plan(revised))
            preview = transactions.inspect_recovery(project)
            owner.write_bytes(b"# Owner edit\n")
            with self.assertRaisesRegex(ValueError, "CONFLICT"):
                transactions.recover(project, preview.digest)
            self.assertEqual(owner.read_bytes(), b"# Owner edit\n")
            owner.write_bytes(b"# Tracker\nKeep indexing open.\n")
            recovery = transactions.inspect_recovery(project)
            transactions.recover(project, recovery.digest)
            self.assertEqual(project.read_files(), start)

    def test_table_criterion_requires_the_exact_adjacent_statement(self):
        from gzlite.records.views import sha

        self.example()
        authority = self.root / "prd-1.0.0.md"
        row = self.groups["requirements"][0]
        heading = "| ID | Requirement | Evidence |\n| --- | --- | --- |\n"
        for cells, status in (
            ("| C-READ | Read a draft | Open the draft |", 2),
            ("| C-READ | Publish a draft | Read a draft |", 1),
            ("| C-READ | Read a draft without permission | Test |", 1),
            ("| C-READ |\n| Read a draft | Test |", 1),
        ):
            with self.subTest(cells=cells):
                authority.write_text(heading + cells + "\n", encoding="utf-8")
                row["authority"]["revision"] = f"sha256:{sha(authority.read_bytes())}"
                self.render()
                self.save()
                self.assertIn("C-READ", self.check(status))

    def test_unrelated_prd_cannot_supply_the_same_criterion(self):
        from gzlite.records.views import sha

        self.example()
        row = self.groups["requirements"][0]
        other = self.root / "prd-1.0.0.md"
        other.write_text("C-READ Preview of a different outcome")
        row["authority"]["revision"] = f"sha256:{sha(other.read_bytes())}"
        self.render()
        self.save()
        self.assertIn(self.review["criterion"], self.check(1))

    @unittest.skipUnless(shutil.which("ssh-keygen"), "Git SSH signing unavailable")
    def test_signed_decision_in_clean_clone(self):

        reviewed = self.example()
        key = self.parent / "fixture"
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True)
        trust = self.parent / "maintainers"
        trust.write_text("editor " + key.with_suffix(".pub").read_text())
        self.review["decision"] = dict(
            status="accepted", revision=reviewed, inventory_confirmed=True, maintainer="editor"
        )
        self.save()
        self.git(
            "-c",
            "user.name=Finch",
            "-c",
            "user.email=finch@example.invalid",
            "-c",
            "gpg.format=ssh",
            "-c",
            f"user.signingkey={key}",
            "commit",
            "--amend",
            "--no-edit",
            "-S",
            "-q",
        )
        clone = self.parent / "clean"
        subprocess.run(["git", "clone", "-q", "--no-local", str(self.root), str(clone)], check=True)
        self.root = clone
        options = ["--allowed-signers", str(trust)]
        self.assertIn("Accepted by editor", self.check(0, *options))
        trust.write_text("guest " + key.with_suffix(".pub").read_text())
        self.assertIn("signer", self.check(1, *options))
