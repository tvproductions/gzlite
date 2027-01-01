"""Reviewed update commands exercise real candidate and recovery storage."""

import contextlib
import io
import json
import os
import subprocess
import unittest
from dataclasses import replace
from unittest import mock

from fixtures_adopters import render_adopter
from test_freshen import REF, FreshenCase, tagged

from gzlite import cli, codex_native, update_store
from gzlite.codex_activation import EFFECTIVE
from gzlite.gitenv import clean_git_env
from gzlite.paths import ADOPTER_FRAGMENT as FRAGMENT

NATIVE = ("--prepare-native", "codex")


@unittest.skipUnless(os.name == "posix", "private storage")
class ReviewedCLI(FreshenCase):
    def setUp(self):
        super().setUp()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True, env=clean_git_env())
        self.directory = self.base / "candidate"
        self.export = ("freshen", "--starter-ref", REF, "--candidate", str(self.directory))
        self.review = (*self.export[:3], "--review", str(self.directory))
        self.release = tagged("0.21.0")
        self.local = self.root / FRAGMENT

    def command(self, *args, code=0, error=""):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                result = cli.main([*args, "--project", str(self.root)])
            except SystemExit as exc:
                result = exc.code
        self.assertEqual(result, code, err.getvalue())
        self.assertIn(error, err.getvalue())
        self.assertNotIn("private green", out.getvalue() + err.getvalue())
        return json.loads(out.getvalue() or "{}")

    def test_cli_round_trip(self):
        render_adopter(self.root, self.release, "claude")
        self.local.write_bytes(b"private green\n" + self.local.read_bytes())
        stock = cli.render_fragment
        self.enterContext(
            mock.patch.object(cli, "render_fragment", lambda *args: "amber\n" + stock(*args))
        )
        original = self.tree()
        before = self.local.read_bytes()
        for args in [
            (*self.export, "--apply"),
            (*self.export, "--review", "x"),
            ("rollback",),
            ("rollback", "--pending", "--update", "x"),
        ]:
            self.command(*args, code=2)
        preview = self.command(*self.export)
        self.assertTrue(preview["conflicts"])
        self.assertIn(FRAGMENT, preview["operations"])
        self.assertIsNone(self.command(*self.review)["fingerprint"])
        self.command(*self.review, "--apply", "--fingerprint", "0" * 64, code=2)
        self.assertEqual(self.tree(), original)
        proposal = self.directory / "proposed" / FRAGMENT
        proposal.write_bytes(
            b"private green\n" + (self.directory / "target" / FRAGMENT).read_bytes()
        )
        digest = self.command(*self.review)["fingerprint"]
        approved = proposal.read_bytes()
        apply = (*self.review, "--apply", "--fingerprint", digest)
        self.command(*apply[:-1], "", code=2)
        proposal.rename(self.base / "saved")
        proposal.symlink_to(self.base / "saved")
        self.command(*apply, code=2)
        proposal.unlink()
        (self.base / "saved").rename(proposal)
        self.local.write_bytes(before + b"edit")
        self.command(*apply, code=2)
        self.local.write_bytes(before)
        result = self.command(*apply)
        self.assertEqual(self.local.read_bytes(), approved)
        self.assertTrue(result["retained_fragment"])
        undo = ("rollback", "--update", result["update_id"])
        reverse = self.command(*undo)["fingerprint"]
        self.assertNotEqual(reverse, digest)
        self.command(*undo, "--apply", "--fingerprint", digest, code=2)
        self.command(*undo, "--apply", "--fingerprint", reverse)
        self.assertEqual(self.local.read_bytes(), before)
        restored = self.tree()
        self.assertEqual({path: restored[path] for path in original}, original)
        retry = self.command(*self.export[:-1], str(self.base / "retry"))
        self.assertEqual(retry["conflicts"], preview["conflicts"])
        self.assertEqual(retry["operations"], preview["operations"])
        self.assertEqual(self.tree(), restored)

    def test_current(self):
        self.current("claude")
        with mock.patch("gzlite.freshen.load_history") as history:
            history.return_value.revisions = {REF}
            history.return_value.release_for.return_value = replace(
                self.release,
                revision=REF,
                version=cli.template_version(),
                fragment_template=self.local.read_text(),
                adr_policy_template=(cli.HERE / cli.ADR_POLICY_SOURCE).read_text(),
            )
            self.command(*self.export)
            digest = self.command(*self.review)["fingerprint"]
            self.assertNotIn(
                "update_id", self.command(*self.review, "--apply", "--fingerprint", digest)
            )

    def test_review_from_0281_delivers_handoff_routing(self):
        published = tagged("0.28.1")
        render_adopter(self.root, published, "claude")
        before = self.local.read_bytes()
        self.assertNotIn(b"## Handoff and resume", before)

        self.command(*self.export)
        proposal = self.directory / "proposed" / FRAGMENT
        self.assertIn(b"## Handoff and resume", proposal.read_bytes())
        self.assertTrue(self.command(*self.review)["fingerprint"])
        self.assertEqual(self.local.read_bytes(), before)

    def test_private_pin(self):
        render_adopter(self.root, self.release, "claude")
        lock = self.lock()
        lock["components"][0]["revision"] = "private green"
        (self.root / ".gzlite/bundle.lock.json").write_text(json.dumps(lock))
        self.command(*self.export)
        self.command(*self.review)
        with mock.patch(
            "gzlite.update_review.plan_freshen", side_effect=cli.AdoptionError("private green")
        ):
            self.command(*self.review, code=2, error="cannot plan review")

    def test_missing_original_selection(self):
        render_adopter(
            self.root, self.release, "codex", components=tuple(cli.bundle()["components"])
        )
        (self.root / EFFECTIVE).write_text('model = "example"\n')
        self.refuse_switch()

    def test_mismatched_original_components(self):
        render_adopter(self.root, self.release, "codex")
        self.refuse_switch()

    def refuse_switch(self):
        self.command(*self.export)
        review = (*self.review, *NATIVE)
        digest = self.command(*review)["fingerprint"]
        before = (self.root / EFFECTIVE).read_bytes()
        with mock.patch.object(codex_native, "Preparation") as host:
            self.command(*review, "--apply", "--fingerprint", digest, code=2)
            host.assert_not_called()
        self.assertEqual(before, (self.root / EFFECTIVE).read_bytes())

    def test_guarded_discovery(self):
        render_adopter(
            self.root, self.release, "codex", components=tuple(cli.bundle()["components"])
        )
        path = self.root / EFFECTIVE
        path.write_bytes(b'model = "example"\n' + path.read_bytes())
        old = path.read_bytes()
        events = []
        failures = []

        def session(binding, *args, **kwargs):
            def verify():
                self.assertIn(binding.revision, path.read_text())
                self.assertEqual(update_store.pending(self.root).phase, "verifying")
                events.append(binding.revision)
                if failures:
                    raise cli.AdoptionError(failures.pop())

            return mock.Mock(verify=verify)

        native = self.enterContext(
            mock.patch.object(codex_native, "Preparation", side_effect=session)
        )
        self.command(*self.export)
        review = (*self.review, *NATIVE)
        digest = self.command(*review)["fingerprint"]
        self.command(
            *self.review,
            "--apply",
            "--fingerprint",
            self.command(*self.review)["fingerprint"],
            code=2,
        )
        native.assert_not_called()
        apply = (*review, "--apply", "--fingerprint", digest)
        proposal = self.directory / "proposed" / FRAGMENT
        content = proposal.read_bytes()
        with mock.patch.object(codex_native, "Preparation") as host:
            host.return_value.prepare.side_effect = lambda **kwargs: proposal.write_bytes(
                content + b"changed\n"
            )
            self.command(*apply, code=2, error="fingerprint")
            self.assertEqual(path.read_bytes(), old)
        proposal.write_bytes(content)
        failures.append("apply")
        self.command(*apply, code=2)
        self.assertEqual(events, [REF, self.release.revision])
        self.assertEqual(path.read_bytes(), old)
        events.clear()
        result = self.command(*apply)
        updated = path.read_bytes()
        self.assertIn(b'model = "example"', updated)
        self.assertIn(b"enabled = false", updated)
        undo = ("rollback", "--update", result["update_id"])
        reverse = self.command(*undo)["fingerprint"]
        write = (*undo, "--apply", "--fingerprint", reverse)
        self.command(*write, code=2)
        path.write_bytes(updated + b"# later user edit\n")
        edited = self.tree()
        self.command(*write, *NATIVE, code=2)
        self.assertEqual(self.tree(), edited)
        path.write_bytes(updated)
        failures.append("undo")
        self.command(*write, *NATIVE, code=2)
        self.assertEqual(events, [REF, self.release.revision, REF])
        self.assertEqual(path.read_bytes(), updated)
        failures.extend(["restore", "undo"])
        self.command(*write, *NATIVE, code=2)
        pending = ("rollback", "--pending")
        recovery = self.command(*pending)["fingerprint"]
        self.command(*apply, code=2, error="update pending")
        self.command(*write, *NATIVE, code=2, error="update pending")
        self.command(*pending, *NATIVE, "--apply", "--fingerprint", recovery)
        self.command(*write, *NATIVE)
        self.assertEqual(path.read_bytes(), old)
