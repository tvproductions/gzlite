"""Replay Git updates with a disposable checkout and isolated native boundary."""

import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from test_codex_activation import git
from test_codex_candidate import NEW, OLD

from gzlite import cli


class Operations(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        self.home = base / "home"
        self.home.mkdir()
        self.root = base / "work"
        self.upstream = base / "upstream"
        self.upstream.mkdir()
        self.enterContext(patch.dict(os.environ, CODEX_HOME=str(self.home)))
        self.enterContext(patch.object(cli, "HERE", base))
        (self.home / "config.toml").write_text(
            f'[projects.{json.dumps(str(self.root))}]\ntrust_level = "trusted"\n'
        )
        self.local = self.root / ".codex/config.toml"
        self.source = self.root / ".codex/config.source.toml"
        git(self.upstream, "init", "-q")
        (self.upstream / ".codex").mkdir()
        (self.upstream / ".codex/config.toml").write_bytes(OLD)
        self.commit()
        self.old = git(self.upstream, "rev-parse", "HEAD")
        git(self.upstream, "clone", "-q", ".", str(self.root))

    def commit(self):
        git(self.upstream, "add", ".")
        git(self.upstream, "commit", "-qm", "fixture")

    def convert(self):
        git(self.upstream, "mv", ".codex/config.toml", ".codex/config.source.toml")
        (self.upstream / ".gitignore").write_text("/.codex/config.toml\n")
        self.commit()
        git(self.root, "pull", "--ff-only")
        self.assertFalse(self.local.exists())

    def invoke(self, *options, error=False) -> Any:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(["codex-activation", "--project", str(self.root), *options])
        self.assertEqual(code, 2 if error else 0, err.getvalue() or out.getvalue())
        return err.getvalue() if error else json.loads(out.getvalue())

    def apply(self, *mode, error=False, reviewed=None):
        fingerprint = reviewed or self.invoke(*mode)["fingerprint"]
        return self.invoke(
            *mode, "--apply", "--prepare-native", "codex", "--fingerprint", fingerprint, error=error
        )

    def test_conversion_and_offline_pull_preserve_previous_activation(self):
        self.convert()
        self.assertIn("fingerprint", self.invoke())
        with patch("gzlite.codex_candidate.prepared") as prepare:
            self.apply()
            prepare.return_value.__enter__.return_value.assert_called_once()
        self.assertEqual(self.local.read_bytes(), OLD)
        reviewed = self.invoke()["fingerprint"]
        (self.upstream / ".codex/config.source.toml").write_bytes(NEW)
        self.commit()
        git(self.root, "pull", "--ff-only")
        with patch("gzlite.codex_candidate.prepared", side_effect=OSError("offline")) as prep:
            self.apply(error=True, reviewed=reviewed)
            prep.assert_not_called()
            self.assertIn("offline", self.apply(error=True))
        self.assertEqual(self.local.read_bytes(), OLD)
        self.assertEqual(self.source.read_bytes(), NEW)
        with patch("gzlite.codex_candidate.prepared"):
            self.apply()
        self.assertEqual(self.local.read_bytes(), NEW)
        self.assertFalse(git(self.root, "status", "--porcelain"))

    def test_trust_changes_during_prepare_block_switch(self):
        self.convert()
        with patch("gzlite.codex_candidate.prepared") as prep:
            prep.return_value.__enter__.side_effect = lambda: (
                self.home / "config.toml"
            ).write_bytes(b"")
            self.apply(error=True)
        self.assertFalse(self.local.exists())

    def test_save_and_restore_after_conversion(self):
        with patch("gzlite.codex_candidate.prepared"):
            self.apply("--save-prior")
            self.convert()
            self.apply("--recover-from", self.old)
        self.assertEqual(self.local.read_bytes(), OLD)

    def test_skipped_conversion_requires_review_and_protects_edits(self):
        self.convert()
        with patch("gzlite.codex_candidate.prepared"):
            self.apply("--recover-from", self.old)
            self.local.write_bytes(OLD + b"# local edit\n")
            self.invoke("--recover-from", self.old, error=True)
        self.assertTrue(self.local.read_bytes().endswith(b"# local edit\n"))

    def test_dirty_tracked_settings_cannot_be_saved_as_verified(self):
        self.local.write_bytes(OLD + b"# local edit\n")
        self.invoke("--save-prior", error=True)

    def test_prior_review_ignores_replacement_objects(self):
        self.convert()
        original = self.invoke("--recover-from", self.old)
        git(self.root, "replace", self.old, "HEAD")
        self.assertEqual(original, self.invoke("--recover-from", self.old))

    def test_settings_only_change_is_visible_without_values(self):
        self.convert()
        with patch("gzlite.codex_candidate.prepared"):
            self.apply()
        self.source.write_bytes(b'model = "private-new"\n' + OLD)
        git(self.root, "commit", "-qam", "settings")
        report = self.invoke()
        self.assertEqual(report["status"], "stale")
        self.assertIn("add model", report["changes"])
        self.assertNotIn("private-new", str(report))

    def test_profile_edit_during_final_probe_rolls_back(self):
        self.convert()
        with patch("gzlite.codex_candidate.prepared") as prep:
            verify = prep.return_value.__enter__.return_value
            verify.side_effect = lambda: (self.home / "config.toml").write_bytes(b"")
            self.apply(error=True)
        self.assertFalse(self.local.exists())

    def test_saved_prior_preserves_reviewed_project_preferences(self):
        prior = b'approval_policy = "on-request"\n' + OLD
        self.local.write_bytes(prior)
        git(self.root, "commit", "-qam", "project preferences")
        old = git(self.root, "rev-parse", "HEAD")
        with patch("gzlite.codex_candidate.prepared"):
            self.apply("--save-prior")
            git(self.root, "mv", ".codex/config.toml", ".codex/config.source.toml")
            (self.root / ".gitignore").write_text("/.codex/config.toml\n")
            git(self.root, "add", ".gitignore")
            git(self.root, "commit", "-qm", "convert")
            self.apply("--recover-from", old)
        self.assertEqual(self.local.read_bytes(), prior)

    def test_recovery_survives_bad_incoming_selection_and_missing_prior_history(self):
        with patch("gzlite.codex_candidate.prepared"):
            self.apply("--save-prior")
            self.convert()
            self.source.write_text("broken = [")
            git(self.root, "commit", "-qam", "bad source")
            with patch("gzlite.codex_operations._prior", side_effect=AssertionError):
                self.apply("--recover-from", self.old)
        self.assertEqual(self.local.read_bytes(), OLD)
        self.assertIn("invalid Codex settings", self.invoke(error=True))
