"""Reviewed updates and their independent undo transactions."""

import os
import subprocess
import sys
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from fixtures_adopters import render_adopter
from test_freshen import REF, FreshenCase, tagged

from gzlite import cli
from gzlite import update_store as store
from gzlite import update_transaction as tx
from gzlite.gitenv import clean_git_env
from gzlite.paths import ADOPTER_FRAGMENT
from gzlite.update_review import export_candidate, review_candidate


def passed():
    pass


def failed():
    raise cli.AdoptionError("verification failed")


@unittest.skipUnless(os.name == "posix", "private recovery")
class TransactionCase(FreshenCase):
    def setUp(self):
        super().setUp()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True, env=clean_git_env())
        render_adopter(self.root, tagged("0.21.0"), "codex")
        self.fragment = self.root / ADOPTER_FRAGMENT
        self.fragment.chmod(0o640)
        candidate = self.base / "review"
        export_candidate(self.root, REF, candidate)
        (candidate / "proposed" / ADOPTER_FRAGMENT).write_bytes(
            b"edited\n" + (candidate / "target" / ADOPTER_FRAGMENT).read_bytes()
        )
        self.plan = review_candidate(self.root, REF, candidate, prepare_native=False)
        (self.root / "obsolete").write_bytes(b"\xff")
        self.plan.deletes.append("obsolete")
        self.plan.before["obsolete"] = b"\xff"
        self.plan.modes["obsolete"] = (self.root / "obsolete").stat().st_mode & 0o777

    def files(self):
        return {k: v for k, v in self.tree().items() if not k.startswith(".git/")}

    def undo(self, uid, digest=None, verify=passed, revert=passed):
        return tx.restore(
            self.root,
            uid,
            pending=uid is None,
            fingerprint=digest,
            verify=verify,
            verify_reversion=revert,
        )["fingerprint"]

    def test_successful_undo(self):
        before = self.files()
        with store.guard(self.root):
            uid = tx.execute(self.plan, passed)
            digest = self.undo(uid)
            self.assertNotEqual(digest, self.plan.fingerprint)
            for ident, fp in [(uid, "stale"), ("a" * 32, None)]:
                with self.assertRaises(cli.AdoptionError):
                    self.undo(ident, fp)
            self.fragment.chmod(0o600)
            updated = self.files()
            with self.assertRaises(cli.AdoptionError):
                self.undo(uid, digest)
            self.assertEqual(self.files(), updated)
            self.fragment.chmod(0o640)
            (self.root / "other").touch()
            self.undo(uid, digest)
            self.assertEqual(self.files(), before | {"other": b""})
            self.assertEqual(self.fragment.stat().st_mode & 0o777, 0o640)
            self.assertTrue((store.location(self.root) / uid / "apply.json").exists())
            with self.assertRaises(cli.AdoptionError):
                self.undo(uid, digest)

    def _interrupt_operation(self, name, after, uid, *, undo):
        rename = os.replace
        remove = os.rmdir

        def interrupt_removal(path, *args, **kwargs):
            if Path(path) == self.root / name:
                if after:
                    remove(path, *args, **kwargs)
                raise SystemExit
            remove(path, *args, **kwargs)

        def interrupt(src, dst):
            if Path(dst) == self.root / name:
                if after:
                    rename(src, dst)
                raise SystemExit
            rename(src, dst)

        with (
            self.subTest(name=name, after=after, undo=undo),
            store.guard(self.root),
            patch("os.replace", interrupt),
            patch("os.rmdir", interrupt_removal),
            self.assertRaises(SystemExit),
        ):
            if uid:
                self.undo(uid, self.undo(uid))
            else:
                tx.execute(self.plan, passed)
        subprocess.run(
            [
                sys.executable,
                "-c",
                """
from pathlib import Path
import sys
from gzlite import update_store as store, update_transaction as tx
root = Path(sys.argv[1])
def restore(fp):
    return tx.restore(root, None, pending=True, fingerprint=fp, verify=lambda: None)
with store.guard(root, recovery=True):
    restore(restore(None)['fingerprint'])
""",
                str(self.root),
            ],
            check=True,
        )

    def _assert_recovered_state(self, expected, obsolete, created, *, undo):
        self.assertEqual(self.files(), expected)
        self.assertEqual(obsolete.exists(), not undo)
        for folder in created:
            self.assertEqual((self.root / folder).is_dir(), undo)

    def test_interruption(self):
        before = self.files()
        obsolete = self.root / "empty"
        obsolete.mkdir(mode=0o700)
        self.plan.directories.append("empty")
        self.plan.modes["empty"] = 0o700
        created = [
            path.relative_to(self.root).as_posix()
            for path in cli._missing_parents(self.root, self.plan.writes)
        ]
        self.assertTrue(created)
        for undo in (False, True):
            uid = tx.execute(self.plan, passed) if undo else None
            expected = self.files() if undo else before
            names = (
                [
                    n
                    for n in [*self.plan.writes, *self.plan.deletes]
                    if n in before and expected.get(n) != before.get(n)
                ]
                if undo
                else list(self.plan.writes)
            )
            for name in [*names, *created, *self.plan.directories]:
                for after in (False, True):
                    self._interrupt_operation(name, after, uid, undo=undo)
                    self._assert_recovered_state(expected, obsolete, created, undo=undo)

    def test_failed_verification(self):
        before = self.files()
        with store.guard(self.root):
            with self.assertRaises(cli.AdoptionError):
                tx.execute(self.plan, failed)
            self.assertEqual(self.files(), before)
            uid = tx.execute(self.plan, passed)
            updated = self.files()
            with self.assertRaises(cli.AdoptionError):
                self.undo(uid, self.undo(uid), failed, failed)
            self.assertEqual(self.files(), updated)
        with store.guard(self.root, recovery=True):
            digest = self.undo(None)
            self.fragment.write_bytes(b"foreign")
            with self.assertRaises(cli.AdoptionError):
                self.undo(None, digest)
            self.assertEqual(self.fragment.read_bytes(), b"foreign")
            self.assertEqual(store.pending(self.root).update_id, uid)

    def test_keeps_user_file_inside_created_directory(self):
        with store.guard(self.root):
            uid = tx.execute(self.plan, passed)
            saved = store.load(self.root, uid)
            folder = next(
                name
                for name, entry in saved.entries.items()
                if entry.directory and entry.before_mode is None
            )
            extra = self.root / folder / "keep"
            extra.write_bytes(b"unrelated")
            self.undo(uid, self.undo(uid))
            self.assertEqual(extra.read_bytes(), b"unrelated")

    def test_deleted_directory_mode(self):
        obsolete = self.root / "old"
        obsolete.mkdir()
        obsolete.chmod(0o755)
        self.plan.directories.append("old")
        self.plan.modes["old"] = 0o755
        with store.guard(self.root):
            uid = tx.execute(self.plan, passed)
            self.assertFalse(obsolete.exists())
            previous = os.umask(0o077)
            try:
                self.undo(uid, self.undo(uid))
            finally:
                os.umask(previous)
            self.assertEqual(obsolete.stat().st_mode & 0o777, 0o755)

    def test_only_latest_update(self):
        with store.guard(self.root):
            first = tx.execute(self.plan, passed)
            digest = self.undo(first)
            second = replace(
                self.plan,
                inputs={},
                missing=set(),
                before={"other": None},
                modes={"other": None},
                writes={"other": "latest"},
                directories=[],
                deletes=[],
                fingerprint="b" * 64,
            )
            latest = tx.execute(second, passed)
            with self.assertRaisesRegex(cli.AdoptionError, "latest"):
                self.undo(first, digest)
            self.assertEqual((self.root / "other").read_text(), "latest")
            self.undo(latest, self.undo(latest))
