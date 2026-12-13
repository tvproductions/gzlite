"""Checkout-local activation transaction failure and recovery."""

import os
import stat
import subprocess
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from gzlite import codex_recovery as recovery
from gzlite.gitenv import clean_git_env

ORIGINAL = b"# private\r\nlocal=true\r\n"
CANDIDATE = b"# private\r\nlocal=true\r\nnew=true\n"
SOURCE = b"new=true\n"


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.config = self.root / ".codex/config.toml"
        self.config.parent.mkdir()
        self.config.write_bytes(ORIGINAL)
        self.config.chmod(0o640)
        self.source = self.config.with_name("config.source.toml")
        self.source.write_bytes(SOURCE)
        self.git("init", "-q")
        self.git("add", ".codex/config.source.toml")
        self.git(
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=test@example.org",
            "commit",
            "-qm",
            "source",
        )

    def git(self, *args: str):
        return subprocess.check_output(["git", *args], cwd=self.root, env=clean_git_env())

    def test_success_records_shared_source_only_after_discovery(self):
        self.assertFalse(recovery.pending(self.root))
        self.assertFalse(recovery.state_dir(self.root).exists())
        with recovery.apply_lock(self.root) as directory:
            base = directory / "applied.toml"

            def verify():
                self.assertEqual(self.config.read_bytes(), CANDIDATE)
                self.assertFalse(base.exists())
                self.assertTrue(recovery.pending(self.root))
                if os.name != "nt":
                    self.assertEqual(stat.S_IMODE(self.config.stat().st_mode), 0o640)
                    self.assertEqual(stat.S_IMODE(directory.stat().st_mode), 0o700)

            recovery.replace_verified(self.root, CANDIDATE, verify)
            self.assertEqual(base.read_bytes(), SOURCE)
        self.assertFalse(recovery.pending(self.root))
        self.assertEqual(self.config.read_bytes(), CANDIDATE)

    def test_failed_discovery_restores_exact_bytes_or_absence(self):
        def fail():
            raise ValueError("failed discovery")

        for existing in (True, False):
            if not existing:
                self.config.unlink()
            with (
                recovery.apply_lock(self.root),
                self.assertRaisesRegex(ValueError, "failed discovery"),
            ):
                recovery.replace_verified(self.root, CANDIDATE, fail)
            self.assertFalse(recovery.pending(self.root))
            self.assertEqual(recovery.read_optional(self.config), ORIGINAL if existing else None)

    def test_busy_checkout_excludes_other_apply_and_recovery(self):
        with recovery.apply_lock(self.root):
            with self.assertRaisesRegex(ValueError, "busy"), recovery.apply_lock(self.root):
                self.fail("entered competing transaction")
            with self.assertRaisesRegex(ValueError, "busy"):
                recovery.recover(self.root)

    def test_interrupt_either_side_of_swap_requires_explicit_recovery(self):
        head = self.git("rev-parse", "HEAD")
        replace = os.replace
        for after in (False, True):

            def interrupt(src, dst, after=after):
                if Path(dst) == self.config:
                    if after:
                        replace(src, dst)
                    raise SystemExit
                replace(src, dst)

            with (
                recovery.apply_lock(self.root),
                patch("os.replace", interrupt),
                self.assertRaises(SystemExit),
            ):
                recovery.replace_verified(self.root, CANDIDATE, lambda: None)
            self.assertEqual(self.config.read_bytes(), CANDIDATE if after else ORIGINAL)
            self.assertTrue(recovery.pending(self.root))
            with self.assertRaisesRegex(ValueError, "recover"), recovery.apply_lock(self.root):
                self.fail("interrupted apply was silently accepted")
            recovery.recover(self.root)
            recovery.recover(self.root)
            self.assertEqual(self.config.read_bytes(), ORIGINAL)
            self.assertEqual(self.git("rev-parse", "HEAD"), head)
            self.assertFalse(recovery.pending(self.root))

    def test_concurrent_edit_preserved_with_private_backup(self):
        def edit():
            self.config.write_bytes(b"# concurrent")
            raise ValueError("failed discovery")

        with (
            recovery.apply_lock(self.root) as directory,
            self.assertRaisesRegex(ValueError, "manual"),
        ):
            recovery.replace_verified(self.root, CANDIDATE, edit)
        with self.assertRaisesRegex(ValueError, "manual"):
            recovery.recover(self.root)
        self.assertEqual(self.config.read_bytes(), b"# concurrent")
        self.assertEqual((directory / "before.toml").read_bytes(), ORIGINAL)

    def test_rollback_io_error_can_be_retried(self):
        def fail():
            raise ValueError("failed discovery")

        replace = os.replace

        def refuse_restore(src, dst):
            if Path(dst) == self.config and Path(src).read_bytes() == ORIGINAL:
                raise PermissionError
            replace(src, dst)

        with (
            recovery.apply_lock(self.root),
            patch("os.replace", refuse_restore),
            self.assertRaisesRegex(ValueError, "recover"),
        ):
            recovery.replace_verified(self.root, CANDIDATE, fail)
        self.assertEqual(self.config.read_bytes(), CANDIDATE)
        recovery.recover(self.root)
        self.assertEqual(self.config.read_bytes(), ORIGINAL)

    def test_stale_input_cannot_be_overwritten(self):
        def edit():
            self.config.write_bytes(b"# edit")

        with recovery.apply_lock(self.root), self.assertRaises(ValueError):
            recovery.replace_verified(self.root, CANDIDATE, lambda: None, recheck=edit)
        self.assertEqual(self.config.read_bytes(), b"# edit")

    @unittest.skipIf(os.name == "nt", "symlink privilege")
    def test_symlink_to_outside_rejected(self):
        directory = recovery.state_dir(self.root)
        directory.symlink_to(self.config.parent)
        with self.assertRaises(ValueError), recovery.apply_lock(self.root):
            self.fail("followed link")
        self.assertEqual(set(self.config.parent.iterdir()), {self.config, self.source})

    def test_source_change_during_final_probe_does_not_accept_base(self):
        def pull():
            self.source.write_bytes(b"# incoming")

        with recovery.apply_lock(self.root) as directory, self.assertRaises(ValueError):
            recovery.replace_verified(self.root, CANDIDATE, pull)
        self.assertFalse((directory / "applied.toml").exists())
        self.assertEqual(self.config.read_bytes(), ORIGINAL)

    def test_head_change_during_final_probe_restores_without_rewinding_git(self):
        head = self.git("rev-parse", "HEAD")

        def advance():
            self.git(
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=test@example.org",
                "commit",
                "-qm",
                "advance",
                "--allow-empty",
            )

        with recovery.apply_lock(self.root), self.assertRaisesRegex(ValueError, "stale"):
            recovery.replace_verified(self.root, CANDIDATE, advance)
        self.assertNotEqual(self.git("rev-parse", "HEAD"), head)
        self.assertEqual(self.config.read_bytes(), ORIGINAL)

    def test_replaced_rollback_scratch_preserved_and_never_installed(self):
        staged = recovery._staged
        replaced = []

        @contextmanager
        def interfere(path, data, *args, **kwargs):
            with staged(path, data, *args, **kwargs) as temp:
                if path == self.config and data == ORIGINAL:
                    other = temp.with_suffix(".other")
                    other.write_bytes(b"competing")
                    os.replace(other, temp)
                    replaced.append(temp)
                yield temp

        def fail():
            raise ValueError("discovery failed")

        with (
            recovery.apply_lock(self.root) as directory,
            patch.object(recovery, "_staged", interfere),
            self.assertRaisesRegex(ValueError, "manual"),
        ):
            recovery.replace_verified(self.root, CANDIDATE, fail)
        self.assertEqual(replaced[0].read_bytes(), b"competing")
        self.assertEqual(self.config.read_bytes(), CANDIDATE)
        self.assertTrue(recovery.pending(self.root))
        self.assertEqual((directory / "before.toml").read_bytes(), ORIGINAL)

    def test_concurrent_edit_after_rollback_swap_retains_backup(self):
        replace = os.replace

        def edit(src, dst):
            replace(src, dst)
            if dst == self.config and self.config.read_bytes() == ORIGINAL:
                self.config.write_bytes(b"concurrent")

        def fail():
            raise ValueError("discovery failed")

        with (
            recovery.apply_lock(self.root) as directory,
            patch("os.replace", edit),
            self.assertRaisesRegex(ValueError, "manual"),
        ):
            recovery.replace_verified(self.root, CANDIDATE, fail)
        self.assertEqual(self.config.read_bytes(), b"concurrent")
        self.assertTrue(recovery.pending(self.root))
        self.assertEqual((directory / "before.toml").read_bytes(), ORIGINAL)

    def test_crash_never_leaves_private_settings_stageable(self):
        import sys

        (self.root / ".gitignore").write_text("/.codex/config.toml\n")
        self.git("add", ".gitignore")
        child = """
import os
from pathlib import Path
from gzlite import codex_recovery
import sys

root = Path(sys.argv[1])
replace = os.replace
def stop(src, dst):
    if Path(dst) == root / ".codex/config.toml":
        os._exit(51)
    replace(src,dst)

os.replace = stop
with codex_recovery.apply_lock(root):
    codex_recovery.replace_verified(root, b"# private candidate", lambda: None)
"""
        result = subprocess.run([sys.executable, "-c", child, str(self.root)], check=False)
        self.assertEqual(result.returncode, 51)
        self.assertNotIn(b"??", self.git("status", "--porcelain", "-uall"))
        self.assertFalse(self.git("add", "-n", "-A"))
        recovery.recover(self.root)
        self.assertEqual(set(self.config.parent.iterdir()), {self.config, self.source})
        self.assertEqual(self.config.read_bytes(), ORIGINAL)

    def test_reject_stageable_git_metadata_inside_worktree(self):
        alternate = self.root / "admin"
        (self.root / ".git").rename(alternate)
        (self.root / ".git").write_text("gitdir: admin\n")
        with self.assertRaises(ValueError), recovery.apply_lock(self.root):
            self.fail("accepted a stageable private directory")
        self.assertFalse((alternate / "gzlite-codex").exists())

    def test_recheck_after_durable_staging_blocks_stale_trust(self):
        def recheck():
            if recovery.pending(self.root):
                raise ValueError("trust changed")

        with recovery.apply_lock(self.root), self.assertRaisesRegex(ValueError, "trust changed"):
            recovery.replace_verified(self.root, CANDIDATE, lambda: None, recheck=recheck)
        self.assertEqual(self.config.read_bytes(), ORIGINAL)
        self.assertFalse(recovery.pending(self.root))

    def test_partial_private_write_does_not_block_recovery(self):
        sync = os.fsync

        def interrupted(fd):
            if os.fstat(fd).st_size == len(CANDIDATE):
                os.ftruncate(fd, 1)
                raise SystemExit
            sync(fd)

        with (
            recovery.apply_lock(self.root),
            patch("os.fsync", interrupted),
            self.assertRaises(SystemExit),
        ):
            recovery.replace_verified(self.root, CANDIDATE, lambda: None)
        recovery.recover(self.root)
        self.assertEqual(self.config.read_bytes(), ORIGINAL)
        self.assertFalse(recovery.pending(self.root))
