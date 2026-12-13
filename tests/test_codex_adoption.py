"""Converted adopters edit only reviewed Git inputs, independent of local activation."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from fixtures_adopters import assume_published_release, render_adopter
from test_codex_activation import git

from gzlite import cli
from gzlite.history import load_history
from gzlite.verification_artifacts import validate_config_files

SOURCE = ".codex/config.source.toml"
LOCAL = ".codex/config.toml"
REF = "a" * 40
PRIVATE = b'model = "checkout-private"\n'


class AdoptionTests(unittest.TestCase):
    def setUp(self):
        assume_published_release(self)
        self.enterContext(patch.object(cli, "_inherited_plugins", return_value={}))
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.local = self.root / LOCAL
        self.source = self.root / SOURCE

    def convert(self, lane="lite", rule="/" + LOCAL):
        git(self.root, "init", "-q")
        profile = self.root / ".gz-skills/settings.json"
        profile.parent.mkdir(exist_ok=True)
        profile.write_text(json.dumps({"schema_version": 1, "profile": lane}))
        self.source.parent.mkdir(exist_ok=True)
        if self.local.exists():
            self.local.rename(self.source)
        else:
            self.source.write_text("# shared\n")
        (self.root / ".gitignore").write_text(rule + "\n")
        git(self.root, "add", SOURCE, ".gitignore")
        git(self.root, "commit", "-qm", "select tracked source")
        self.local.write_bytes(PRIVATE)

    def invoke(self, command, *args, reject=False) -> dict[str, Any]:
        argv = [command, "--project", str(self.root), *args]
        if command != "status":
            argv.extend(["--starter-ref", REF])
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(argv)
        self.assertEqual(code, 2 if reject else 0, out.getvalue() + err.getvalue())
        self.assertEqual(self.local.read_bytes(), PRIVATE)
        if reject:
            return {"error": err.getvalue()}
        self.assertNotIn("checkout-private", self.source.read_text())
        return json.loads(out.getvalue())

    def test_configure_localize_status(self):
        self.convert()
        self.assertIn(SOURCE, self.invoke("configure")["writes"])
        self.assertIn("codex-activation", self.invoke("configure", "--apply")["codex_activation"])
        self.assertIn("codex-activation", self.invoke("status")["codex_activation"])
        self.assertEqual(self.invoke("status")["status"], "configured")
        self.source.write_text(self.source.read_text().replace("enabled = true", "enabled = false"))
        self.assertIn("conflicts", self.invoke("status", reject=True)["error"])
        result = self.invoke("localize", "--host", "codex", "--apply")
        self.assertEqual(result["writes"], [SOURCE])
        self.assertIn("codex-activation", result["codex_activation"])
        self.assertEqual(self.invoke("status")["status"], "configured")

    def drift(self, command):
        plan = self.invoke(command)
        self.assertIn(SOURCE, [item["path"] for item in plan["writes"]])
        self.assertEqual(plan["codex_native"]["revision"], REF)
        args = ["--apply", "--fingerprint", plan["fingerprint"]]
        self.assertIn(
            "codex-activation",
            self.invoke(command, *args, "--prepare-native", "codex", reject=True)["error"],
        )
        self.invoke(command, *args)
        self.assertIn(REF, self.source.read_text())
        self.assertEqual(self.invoke("status")["status"], "configured")

    def test_heavy_migrate(self):
        release = next(r for r in load_history().releases if r.version == "0.13.0")
        render_adopter(self.root, release, "codex")
        self.convert("heavy")
        self.drift("migrate")

    def test_lite_freshen(self):
        cli.configure(self.root, "b" * 40, apply=True)
        self.convert()
        self.drift("freshen")

    def test_missing_tracked_source_never_falls_back_to_local(self):
        self.convert()
        self.source.unlink()
        self.invoke("configure", "--apply", reject=True)

    def test_hardlinked_private_settings_are_never_shared(self):
        self.convert()
        self.source.unlink()
        self.source.hardlink_to(self.local)
        self.invoke("configure", "--apply", reject=True)

    def test_file_only_configuration_does_not_bootstrap_local_file(self):
        self.convert()
        self.local.unlink()
        cli.configure(self.root, REF, apply=True)
        self.assertFalse(self.local.exists())
        self.assertIn(REF, self.source.read_text())

    def test_conversion_requires_exact_ignore(self):
        self.convert(rule="config.toml")
        self.invoke("configure", "--apply", reject=True)

    def test_removed_source_with_ignore_marker(self):
        self.convert()
        self.source.unlink()
        git(self.root, "commit", "-qam", "remove source")
        self.invoke("configure", "--apply", reject=True)

    def test_preexisting_ignore_rule_is_not_conversion(self):
        (self.root / ".gitignore").write_text("/" + LOCAL + "\n")
        self.assertIn(LOCAL, cli.configure(self.root, REF)["writes"])
        git(self.root, "init", "-q")
        git(self.root, "add", ".gitignore")
        git(self.root, "commit", "-qm", "legacy ignore")
        self.assertIn(LOCAL, cli.configure(self.root, REF, apply=True)["writes"])
        self.assertFalse(self.source.exists())

    def test_removed_source_with_applied_state(self):
        self.convert()
        state = self.root / ".git/gzlite-codex"
        state.mkdir(mode=0o700)
        (state / "applied.toml").write_bytes(self.source.read_bytes())
        self.source.unlink()
        (self.root / ".gitignore").unlink()
        git(self.root, "commit", "-qam", "remove source and rule")
        self.invoke("localize", "--host", "codex", "--apply", reject=True)

    def test_verify_source(self):
        self.convert()
        self.source.write_text("broken = [")
        with self.assertRaisesRegex(ValueError, "config.source.toml"):
            validate_config_files(self.root, {Path(SOURCE)})
