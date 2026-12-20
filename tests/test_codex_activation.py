"""Exercise checkout-local activation through the public command with an isolated profile."""

import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from gzlite import cli
from gzlite.gitenv import clean_git_env


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", *args],
        cwd=root,
        env=clean_git_env(),
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    ).stdout.strip()


class ActivationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parent = Path(temp.name).resolve()
        self.root = self.parent / "checkout"
        self.publisher = self.parent / "publisher"
        self.home = self.parent / "home"
        self.home.mkdir()
        self.user = self.home / "config.toml"
        self.user.write_text('model = "private-model"\n', encoding="utf-8")
        self.enterContext(patch.dict(os.environ, {"CODEX_HOME": str(self.home)}))
        self.enterContext(patch("shutil.which", return_value=None))
        for path in (self.root, self.publisher):
            path.mkdir()
            git(path, "init", "-q", "-b", "main")
            # Keep background Git writes out of the before-and-after snapshots.
            git(path, "config", "--local", "maintenance.auto", "false")
        folder = self.root / ".codex"
        folder.mkdir()
        self.source = folder / "config.source.toml"
        self.local = folder / "config.toml"
        self.selection = self.publish("0.17.4")
        self.enterContext(patch.object(cli, "HERE", self.publisher))

    def publish(self, version: str) -> str:
        for relative in (
            "bundle.json",
            ".agents/plugins/marketplace.json",
            ".claude-plugin/marketplace.json",
            "plugins/gzlite/.codex-plugin/plugin.json",
            "plugins/gzlite/.claude-plugin/plugin.json",
        ):
            target = self.publisher / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            data = (cli.HERE / relative).read_text(encoding="utf-8")
            target.write_text(
                data.replace(cli.marketplace(), "gzlite-" + version.replace(".", "-")).replace(
                    cli.template_version(), version
                ),
                encoding="utf-8",
            )
        git(self.publisher, "add", ".")
        git(self.publisher, "commit", "-qm", version)
        git(self.publisher, "tag", "-a", "v" + version, "-m", "fixture")
        revision = git(self.publisher, "rev-parse", "HEAD")
        return cli.project_config("", revision).replace(
            cli.marketplace(), "gzlite-" + version.replace(".", "-")
        )

    def commit(self):
        git(self.root, "add", ".")
        git(self.root, "commit", "-qm", "fixture")

    def convert(self):
        self.source.write_text(self.selection, encoding="utf-8")
        (self.root / ".gitignore").write_text("/.codex/config.toml\n", encoding="utf-8")
        self.commit()

    def snapshot(self):
        return {p: p.read_bytes() for p in self.parent.rglob("*") if p.is_file()}

    def invoke(self, *args: str, blocked=False) -> dict[str, Any]:
        before = self.snapshot()
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(["codex-activation", "--project", str(self.root), *args])
        self.assertEqual(before, self.snapshot())
        self.assertNotIn("private-", out.getvalue() + err.getvalue())
        self.assertEqual(code, 2 if blocked else 0, err.getvalue())
        return {"error": err.getvalue()} if blocked else json.loads(out.getvalue())

    def test_preview_offline_legacy_bootstrap_current_and_stale(self):
        self.assertEqual(self.invoke()["mode"], "empty")
        self.local.write_text(self.selection, encoding="utf-8")
        self.commit()
        self.assertEqual(self.invoke()["mode"], "legacy")
        git(self.root, "rm", "-q", ".codex/config.toml")
        self.source.parent.mkdir(exist_ok=True)
        self.convert()
        missing = self.invoke()
        self.assertIsNone(missing["effective"])
        self.assertEqual(missing["desired"]["marketplace"], "gzlite-0-17-4")
        self.assertEqual(missing["release"], "local-tag")
        self.assertEqual(missing["observed"], "unknown")
        self.assertIn("Codex CLI unavailable", missing["pending"])
        self.local.write_text("# private-comment\n" + self.selection, encoding="utf-8")
        current = self.invoke()
        self.assertEqual(current["status"], "current")
        self.local.write_text(
            self.selection.replace("0-17-4", "0-17-3").replace(
                git(self.publisher, "rev-parse", "HEAD"), "a" * 40
            ),
            encoding="utf-8",
        )
        stale = self.invoke()
        self.assertEqual(stale["effective"]["revision"], "a" * 40)
        self.assertEqual(stale["status"], "stale")
        self.assertNotEqual(stale["fingerprint"], current["fingerprint"])
        self.user.write_text("model='private-changed'\n", encoding="utf-8")
        self.assertNotEqual(stale["fingerprint"], self.invoke()["fingerprint"])

    def test_refuse_tracked_local_and_symlink(self):
        self.convert()
        self.local.symlink_to(self.user)
        self.assertIn("symlink", self.invoke(blocked=True)["error"])
        self.local.unlink()
        self.local.write_text(self.selection, encoding="utf-8")
        git(self.root, "add", "-f", ".codex/config.toml")
        self.assertIn("tracked", self.invoke(blocked=True)["error"])

    def test_refuse_wrong_release_commit(self):
        self.selection = self.selection.replace(git(self.publisher, "rev-parse", "HEAD"), "f" * 40)
        self.convert()
        self.assertIn("release", self.invoke(blocked=True)["error"])

    def test_local_disable_is_visible_even_when_pins_match(self):
        self.convert()
        self.local.write_text(
            self.selection.replace("enabled = true", "enabled = false", 1), encoding="utf-8"
        )
        report = self.invoke()
        self.assertEqual(report["status"], "stale")
        self.assertIs(report["desired"]["enabled"]["superpowers"], True)
        self.assertIs(report["effective"]["enabled"]["superpowers"], False)
