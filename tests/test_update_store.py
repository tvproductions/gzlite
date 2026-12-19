"""Checkout-wide writer exclusion and recovery evidence."""

import argparse
import errno
import os
import shutil
import stat
import subprocess
import unittest
from unittest.mock import patch

from fixtures_adopters import render_adopter
from test_freshen import REF, FreshenCase, tagged

from gzlite import cli, codex_operations, codex_recovery, freshen, migrate
from gzlite import update_store as store
from gzlite.gitenv import clean_git_env
from gzlite.paths import ADOPTER_FRAGMENT, BUNDLE_LOCK
from gzlite.update_review import export_candidate, review_candidate


@unittest.skipUnless(os.name == "posix", "private recovery")
class StoreCase(FreshenCase):
    def setUp(self):
        super().setUp()
        self.git("init", "-q")
        render_adopter(self.root, tagged("0.21.0"), "codex")
        (self.root / ADOPTER_FRAGMENT).chmod(0o640)
        candidate = self.base / "review"
        export_candidate(self.root, REF, candidate)
        (candidate / "proposed" / ADOPTER_FRAGMENT).write_bytes(
            b"edited\n" + (candidate / "target" / ADOPTER_FRAGMENT).read_bytes()
        )
        self.plan = review_candidate(self.root, REF, candidate, prepare_native=False)
        self.directory = self.root / ".git/gzlite-updates"

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], env=clean_git_env(), check=True)

    def tree(self, root=None):
        return {k: v for k, v in super().tree(root).items() if not k.startswith(".git/")}

    def test_interrupted_initialization(self):
        self.directory.mkdir(mode=0o700)
        scratch = self.directory / ".gzlite-5u5g_4ht.tmp"
        scratch.touch(mode=0o600)
        scratch.write_bytes(b"incomplete")
        with store.guard(self.root):
            saved = store.begin(self.plan)
            self.assertEqual(store.pending(self.root), saved)
        (self.directory / "state.json").unlink()
        for recovery in (True, False):
            with self.assertRaises(cli.AdoptionError), store.guard(self.root, recovery=recovery):
                self.fail()

    def test_guard_resolves_git_location_once_for_its_checkout(self):
        with patch.object(codex_recovery, "_git", wraps=codex_recovery._git) as git:
            with store.guard(self.root):
                self.assertEqual(store.location(self.root), self.directory)
                self.assertEqual(store.location(self.root), self.directory)
                self.assertEqual(git.call_count, 1)
            self.assertEqual(store.location(self.root), self.directory)
            self.assertEqual(git.call_count, 2)

    def test_guard_rejects_git_directory_replaced_while_locked(self):
        marker = self.root / ".git"
        old = self.base / "old-git"
        with store.guard(self.root):
            marker.rename(old)
            self.git("init", "-q")
            try:
                with self.assertRaisesRegex(ValueError, "Git directory changed"):
                    store.location(self.root)
            finally:
                shutil.rmtree(marker)
                old.rename(marker)

    def test_unsupported_directory_sync(self):
        before = self.tree()
        sync = os.fsync

        def unsupported(fd):
            if stat.S_ISDIR(os.fstat(fd).st_mode):
                raise OSError(code, "unsupported")
            sync(fd)

        for code in (errno.EINVAL, errno.ENOTSUP):
            with (
                store.guard(self.root),
                patch("os.fsync", unsupported),
                self.assertRaises(OSError) as failure,
            ):
                store.begin(self.plan)
            self.assertEqual(failure.exception.errno, code)
            self.assertFalse((self.directory / "state.json").exists())
        self.assertEqual(self.tree(), before)

    def test_snapshot_round_trip(self):
        self.git(
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=test@example.org",
            "commit",
            "--allow-empty",
            "-qm",
            "fixture",
        )
        other = self.base / "other"
        self.git("worktree", "add", "--detach", "-q", str(other))
        marker = other / ".git"
        linked = marker.read_bytes()
        with store.guard(other):
            self.assertNotEqual(store.location(other), self.directory)
            marker.write_text(f"gitdir: {self.root / '.git'}\n", encoding="utf-8")
            try:
                with self.assertRaisesRegex(ValueError, "Git directory changed"):
                    store.location(other)
            finally:
                marker.write_bytes(linked)
        (self.root / "obsolete").touch()
        self.plan.deletes.append("obsolete")
        self.plan.before["obsolete"] = b""
        self.plan.modes["obsolete"] = 0o644
        (self.root / "obsolete").chmod(0o644)
        with store.guard(self.root):
            saved = store.begin(self.plan)
            self.assertEqual(store.load(self.root, saved.update_id), saved)
            self.assertTrue(
                {ADOPTER_FRAGMENT, BUNDLE_LOCK, ".codex/config.toml", "obsolete"}
                <= saved.entries.keys()
            )
            for name, entry in saved.entries.items():
                if not entry.directory:
                    self.assertEqual(entry.before, self.tree().get(name))
                    self.assertEqual(entry.before_mode, self.plan.modes[name])
            self.assertTrue(
                any(e.before is None and not e.directory for e in saved.entries.values())
            )
            shutil.copytree(
                self.directory, codex_recovery.state_dir(other).parent / "gzlite-updates"
            )
            with self.assertRaises(cli.AdoptionError):
                store.load(other, saved.update_id)
            store.finish(saved, "aborted")
            self.assertNotEqual(store.begin(self.plan).update_id, saved.update_id)

    def test_codex_recovery_excludes_update(self):
        with store.guard(self.root):
            native = codex_recovery.state_dir(self.root)
            native.mkdir(mode=0o700)
            (native / "pending.json").touch()
            with self.assertRaisesRegex(cli.AdoptionError, "Codex recovery pending"):
                store.begin(self.plan)
            with self.assertRaisesRegex(cli.AdoptionError, "no pending"):
                store.pending(self.root)

    def test_undo_journal(self):
        with store.guard(self.root):
            saved = store.begin(self.plan)
            store.finish(saved, "completed")
            accepted = store.load(self.root, saved.update_id)
            undo = store.begin_undo(accepted)
            store.journal(undo, "restoring")
        with store.guard(self.root, recovery=True):
            resumed = store.pending(self.root)
            self.assertEqual((resumed.direction, resumed.phase), ("undo", "restoring"))
            self.assertEqual(resumed.entries, saved.entries)
            store.finish(resumed, "aborted")
            self.assertEqual(store.load(self.root, saved.update_id), accepted)

    def test_fail_closed(self):
        before = self.tree()
        with store.guard(self.root):
            with self.assertRaisesRegex(cli.AdoptionError, "busy"), store.guard(self.root):
                self.fail()
            with (
                patch.object(codex_recovery, "_staged", side_effect=OSError(errno.ENOSPC, "full")),
                self.assertRaises(OSError),
            ):
                store.begin(self.plan)
        self.directory.chmod(0o755)
        with self.assertRaises(cli.AdoptionError), store.guard(self.root):
            self.fail()
        self.directory.chmod(0o700)
        with store.guard(self.root):
            saved = store.begin(self.plan)
        self.assertEqual(self.run_cli()[0], 0)
        for action in (
            lambda: cli.configure(self.root, REF, apply=True),
            lambda: cli.localize(self.root, REF, host="codex", apply=True),
            lambda: freshen.freshen(
                self.root, ref=REF, apply=True, fingerprint=self.plan.fingerprint
            ),
            lambda: migrate.migrate(
                self.root, ref=REF, apply=True, fingerprint=self.plan.fingerprint
            ),
            lambda: codex_operations.run(
                argparse.Namespace(
                    project=self.root,
                    apply=True,
                    save_prior=False,
                    recover_from=None,
                    recover=True,
                    prepare_native=None,
                    fingerprint=None,
                )
            ),
        ):
            with self.assertRaisesRegex(cli.AdoptionError, "pending"):
                action()
        with self.assertRaisesRegex(cli.AdoptionError, "pending"), store.guard(self.root):
            self.fail()
        with store.guard(self.root, recovery=True):
            (self.directory / saved.update_id / "apply.json").write_bytes(b"{}")
            with self.assertRaises(cli.AdoptionError):
                store.load(self.root, saved.update_id)
        self.assertEqual(self.tree(), before)
