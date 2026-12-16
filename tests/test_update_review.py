"""Private candidate review and stale or altered inputs."""

import json
import os
import shutil
import subprocess
import unittest
from dataclasses import replace
from unittest import mock

from fixtures_adopters import render_adopter
from test_freshen import REF, FreshenCase, tagged

from gzlite import cli
from gzlite.gitenv import clean_git_env
from gzlite.paths import ADOPTER_FRAGMENT as FRAGMENT
from gzlite.update_review import export_candidate, review_candidate


@unittest.skipUnless(os.name == "posix", "private directory permissions")
class CandidateCase(FreshenCase):
    def setUp(self):
        super().setUp()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True, env=clean_git_env())
        self.directory = self.base / "candidate"
        self.local = self.root / FRAGMENT
        self.proposal = self.directory / "proposed" / FRAGMENT
        self.release = tagged("0.21.0")

    def review(self, native=False):
        return review_candidate(self.root, REF, self.directory, prepare_native=native)

    def test_export_review(self):
        render_adopter(self.root, self.release, "codex")
        self.local.write_bytes(b"private green\n" + self.local.read_bytes())
        before = self.tree()
        stock = cli.render_fragment
        with mock.patch.object(cli, "render_fragment", lambda *args: "amber\n" + stock(*args)):
            result = export_candidate(self.root, REF, self.directory)
            self.assertNotIn("private green", json.dumps(result))
            self.assertNotIn(b"private green", (self.directory / "manifest.json").read_bytes())
            self.assertIsNone(self.review().fingerprint)
            target = (self.directory / "target" / FRAGMENT).read_bytes()
            self.proposal.write_bytes(target)
            first = self.review()
            self.assertTrue(first.fingerprint)
            self.assertEqual(first, self.review())
            self.assertNotEqual(first.fingerprint, self.review(True).fingerprint)
            self.proposal.write_bytes(b"chosen\n" + target)
            second = self.review()
            self.assertNotEqual(first.fingerprint, second.fingerprint)
            self.assertEqual(second.writes[FRAGMENT].encode(), self.proposal.read_bytes())
            self.assertIn(before[FRAGMENT].decode(), second.writes.values())
            self.assertEqual(self.tree(), before)

    def test_local_only(self):
        self.current()
        with mock.patch("gzlite.freshen.load_history") as history:
            history.return_value.revisions = {REF}
            history.return_value.release_for.return_value = replace(
                self.release,
                revision=REF,
                version=cli.template_version(),
                fragment_template=self.local.read_text(),
                adr_policy_template=(cli.HERE / cli.ADR_POLICY_SOURCE).read_text(),
            )
            for index in range(2):
                self.directory = self.base / str(index)
                export_candidate(self.root, REF, self.directory)
                self.assertEqual(self.review().writes, {})
                if index:
                    (self.directory / "proposed" / FRAGMENT).write_bytes(
                        self.local.read_bytes() + b"new\n"
                    )
                    self.assertIn(self.local.read_text(), self.review().writes.values())
                self.local.write_bytes(b"local\n" + self.local.read_bytes())

    def test_refuse_untrusted_candidate(self):
        render_adopter(self.root, self.release, "codex", mode="local")
        policy = self.root / cli.ADR_POLICY_DESTINATION
        original = policy.read_bytes()
        policy.write_bytes(b"adapted")
        with self.assertRaises(cli.AdoptionError):
            export_candidate(self.root, REF, self.directory)
        self.assertFalse(self.directory.exists())
        policy.write_bytes(original)
        with self.assertRaises(cli.AdoptionError):
            export_candidate(self.root, REF, self.root / "inside")
        export_candidate(self.root, REF, self.directory)
        with self.assertRaises(cli.AdoptionError):
            export_candidate(self.root, REF, self.directory)
        before = self.tree()
        proposal = self.proposal.read_bytes()
        host = self.directory / "proposed/.codex/config.toml"
        extra = self.directory / "extra"
        for change in (
            lambda: self.proposal.write_bytes(proposal.replace(REF.encode(), b"wrong")),
            lambda: self.proposal.write_bytes(
                proposal.replace(b"[identified ADR", b"![identified ADR")
            ),
            lambda: self.proposal.write_bytes(
                proposal.replace(b"[immutable canonical", rb"\[immutable canonical")
            ),
            lambda: self.proposal.unlink(),
            lambda: self.proposal.rename(self.proposal.with_name(FRAGMENT.lower())),
            lambda: extra.write_bytes(b""),
            lambda: host.write_bytes(b"edited"),
            lambda: (self.proposal.unlink(), self.proposal.symlink_to(self.local)),
            lambda: (self.proposal.unlink(), self.proposal.hardlink_to(self.local)),
        ):
            copy = self.base / "copy"
            shutil.copytree(self.directory, copy)
            change()
            with self.assertRaises(cli.AdoptionError):
                self.review()
            self.assertEqual(before, self.tree())
            shutil.rmtree(self.directory)
            copy.rename(self.directory)
        another = self.base / "another"
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.invalid",
                "commit",
                "--allow-empty",
                "-qm",
                "fixture",
            ],
            cwd=self.root,
            check=True,
            env=clean_git_env(),
        )
        subprocess.run(
            ["git", "worktree", "add", "-q", "--detach", str(another)],
            cwd=self.root,
            check=True,
            env=clean_git_env(),
        )
        shutil.copytree(
            self.root, another, ignore=shutil.ignore_patterns(".git"), dirs_exist_ok=True
        )
        with self.assertRaises(cli.AdoptionError):
            export_candidate(another, REF, self.root / ".git" / "inside")
        with self.assertRaises(cli.AdoptionError):
            review_candidate(another, REF, self.directory, prepare_native=False)

    def test_other_repository(self):
        render_adopter(self.root, self.release, "claude")
        other, admin = self.base / "other", self.base / "admin"
        subprocess.run(
            ["git", "init", "-q", "--separate-git-dir", str(admin), str(other)],
            check=True,
            env=clean_git_env(),
        )
        for parent in (other, admin / "objects"):
            with self.subTest(parent=parent), self.assertRaises(cli.AdoptionError):
                export_candidate(self.root, REF, parent / "private")
            self.assertFalse((parent / "private").exists())

    def test_inactive_policy(self):
        render_adopter(self.root, self.release, "claude")
        export_candidate(self.root, REF, self.directory)
        proposal = self.proposal.read_bytes()
        for delimiter in (b"<!--", b"~~~", b"```"):
            self.proposal.write_bytes(delimiter + b"\n\n" + proposal)
            with self.subTest(delimiter=delimiter), self.assertRaises(cli.AdoptionError):
                self.review()

    def test_replacement_at_open(self):
        render_adopter(self.root, self.release, "codex")
        export_candidate(self.root, REF, self.directory)
        other = self.base / "other"
        shutil.copy2(self.proposal, other)
        real_open = os.open

        def replace_at_open(path, flags, *args, **kwargs):
            if path == self.proposal:
                self.proposal.unlink()
                self.proposal.symlink_to(other)
            return real_open(path, flags, *args, **kwargs)

        with mock.patch.object(os, "open", replace_at_open), self.assertRaises(cli.AdoptionError):
            self.review()
        self.assertTrue(self.proposal.is_symlink())

    def test_unknown(self):
        self.configure()
        with self.assertRaises(cli.AdoptionError):
            export_candidate(self.root, REF, self.directory)
        self.assertFalse(self.directory.exists())

    def test_altered_provenance(self):
        render_adopter(self.root, self.release, "codex")
        lock = self.lock()
        lock["adr_policy"]["source_path"] = "other.md"
        (self.root / ".gzlite/bundle.lock.json").write_text(json.dumps(lock))
        with self.assertRaises(cli.AdoptionError):
            export_candidate(self.root, REF, self.directory)
        self.assertFalse(self.directory.exists())
