"""``gzlite freshen``: bring a gzlite adopter to the running release."""

from __future__ import annotations

import contextlib
import io
import json
import shutil
import tempfile
import tomllib
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

from fixtures_adopters import FIXTURE_COMPONENTS, assume_published_release, render_adopter

from gzlite import cli, codex_native
from gzlite.freshen import SPEC
from gzlite.history import load_history
from gzlite.native_json import document

REF = "a" * 40  # the running release's revision
OLD = "b" * 40  # an older gzlite revision the adopter recorded
SAVED = ".gzlite/migrated/freshen-"
ADR_0003 = "docs/decisions/ADR-0003-001-own-bootstrap-verification-in-the-starter.md"
WORKFLOW = ".github/workflows/verify-python.yml"
CHECKOUT = Path(__file__).resolve().parents[1]
HISTORY = load_history()
PYPROJECT = (
    '[project]\nname = "fixture"\nversion = "0.1.0"\n\n[dependency-groups]\ndev = [\n'
    '    "gzlite[verification] @ git+https://github.com/tvproductions/gzlite.git@{sha}",\n]\n'
)


def tagged(version: str):
    return next(release for release in HISTORY.releases if release.version == version)


class FreshenCase(unittest.TestCase):
    def setUp(self):
        assume_published_release(self)
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.root = self.base / "project"
        self.root.mkdir()
        inherited = mock.patch.object(cli, "_inherited_plugins", return_value={})
        inherited.start()
        self.addCleanup(inherited.stop)

    def configure(
        self,
        host: str = "codex",
        ref: str = OLD,
        parts: tuple[dict[str, Any], ...] = FIXTURE_COMPONENTS,
        adr_policy: str | None = None,
    ) -> None:
        """Adopt as an older gzlite revision did: its own ref and component pins."""
        real = cli.bundle()
        older = {**real, "components": [dict(part) for part in parts]}
        with (
            mock.patch.object(cli, "bundle", return_value=older),
            mock.patch.object(cli, "validate_bundle"),
        ):
            cli.configure(self.root, ref, host=host, apply=True, adr_policy=adr_policy)

    def current(self, host: str = "codex", adr_policy: str | None = None) -> None:
        """Adopt exactly as the running release does."""
        cli.configure(self.root, REF, host=host, apply=True, adr_policy=adr_policy)

    def tree(self, root: Path | None = None) -> dict[str, bytes]:
        root = root or self.root
        return {
            p.relative_to(root).as_posix(): p.read_bytes()
            for p in sorted(root.rglob("*"))
            if p.is_file()
        }

    def run_cli(self, *args: str, root: Path | None = None) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        argv = ["freshen", "--project", str(root or self.root), "--starter-ref", REF, *args]
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(argv)
        return code, out.getvalue(), err.getvalue()

    def preview(self) -> dict[str, Any]:
        code, out, err = self.run_cli()
        self.assertEqual(code, 0, err)
        return json.loads(out)

    def apply(self) -> dict[str, Any]:
        planned = self.preview()
        self.assertEqual(planned["status"], "preview")
        code, out, err = self.run_cli("--apply", "--fingerprint", planned["fingerprint"])
        self.assertEqual(code, 0, err)
        return json.loads(out)

    def refused(self, *args: str, root: Path | None = None) -> str:
        root = root or self.root
        before = self.tree(root)
        code, out, err = self.run_cli(*args, root=root)
        self.assertEqual(code, 2, out)
        self.assertTrue(err.startswith("adoption blocked: "), err)
        self.assertEqual(self.tree(root), before)
        return err

    def assert_current(self) -> dict[str, Any]:
        """Preview and ``--apply`` both report current and write nothing."""
        before = self.tree()
        planned = self.preview()
        self.assertEqual(planned["status"], "current", planned)
        self.assertEqual(planned["writes"], [])
        self.assertEqual(planned["replaced"], [])
        self.assertIsNone(planned["fingerprint"])
        code, out, err = self.run_cli("--apply", "--fingerprint", "0" * 64)
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["status"], "current")
        self.assertEqual(self.tree(), before)
        return planned

    def crlf(self) -> None:
        """Check every file out with CRLF line endings, as git autocrlf does."""
        for name in self.tree():
            path = self.root / name
            path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))

    def two_hosts(self, ref: str, parts: tuple[dict[str, Any], ...] = FIXTURE_COMPONENTS) -> None:
        """Codex recorded in the lock, Claude configured earlier with its own files."""
        self.configure("codex", ref=ref, parts=parts)
        claude = self.base / "claude"
        claude.mkdir()
        with mock.patch.object(self, "root", claude):
            self.configure("claude", ref=ref, parts=parts)
        shutil.copytree(claude / ".claude", self.root / ".claude")

    def lock(self) -> dict[str, Any]:
        return json.loads((self.root / ".gzlite/bundle.lock.json").read_bytes())

    @staticmethod
    def written(planned: dict[str, Any]) -> list[str]:
        return [item["path"] for item in planned["writes"]]

    @staticmethod
    def texts(planned: dict[str, Any]) -> list[str]:
        return [item["finding"] for item in planned["findings"]]

    def expected(self, name: str, host: str = "codex", adr_policy: str | None = None) -> bytes:
        """What the running release writes at ``REF`` for ``name``, in an empty project."""
        other = self.base / "expected"
        if not other.exists():
            other.mkdir()
            cli.configure(other, REF, host=host, apply=True, adr_policy=adr_policy)
        return (other / name).read_bytes()


class CodexPreparationTests(FreshenCase):
    def test_preview_identifies_codex_target_and_file_apply_leaves_discovery_pending(self):
        self.configure()
        before = self.tree()
        with mock.patch("shutil.which", side_effect=AssertionError("Codex was invoked")):
            preview = self.preview()
            self.assertEqual(self.tree(), before)
            self.assertEqual(preview["codex_native"]["revision"], REF)
            self.assertTrue(preview["codex_native"]["changes_discovery"])
            result = self.apply()
        self.assertEqual(result["codex_native"]["status"], "pending")

    def test_prepare_missing_codex_preserves_the_existing_binding(self):
        self.configure()
        planned = self.preview()
        with mock.patch("shutil.which", return_value=None):
            err = self.refused(
                "--apply", "--fingerprint", planned["fingerprint"], "--prepare-native", "codex"
            )
        self.assertIn("Codex CLI", err)

    def test_wrong_cached_revision_is_rejected_before_writing(self):
        self.configure()
        planned = self.preview()
        name = planned["codex_native"]["marketplace"]
        profile = self.base / "profile"
        snapshot = profile / ".tmp/marketplaces" / name
        snapshot.mkdir(parents=True)
        for part in cli.bundle()["components"] + cli.starter_plugins():
            version = part.get("release", cli.template_version()).removeprefix("v")
            (profile / "plugins/cache" / name / part["name"] / version).mkdir(parents=True)
        candidate_config = tomllib.loads(cli.project_config("", REF))
        layer = {"name": {"type": "project", "dotCodexFolder": str(self.root / ".codex")}}
        project = codex_native.Discovery(profile, candidate_config, [layer], frozenset())
        outside = codex_native.Discovery(profile, {}, [], frozenset())
        with (
            mock.patch("shutil.which", return_value="codex"),
            mock.patch.object(codex_native, "_inspect", side_effect=[outside, project, project]),
            mock.patch.object(codex_native, "_run", return_value=f"{snapshot}\n{'0' * 40}\n"),
        ):
            err = self.refused(
                "--apply", "--fingerprint", planned["fingerprint"], "--prepare-native", "codex"
            )
        self.assertIn("does not match pinned revision", err)

    def test_outside_activation_blocks_refresh_of_an_unprepared_target(self):
        self.configure()
        planned = self.preview()
        profile = self.base / "profile"
        candidate_config = tomllib.loads(cli.project_config("", REF))
        layer = {"name": {"type": "project", "dotCodexFolder": str(self.root / ".codex")}}
        project = codex_native.Discovery(profile, {}, [layer], frozenset())
        outside = codex_native.Discovery(profile, candidate_config, [], frozenset())
        with (
            mock.patch("shutil.which", return_value="codex"),
            mock.patch.object(codex_native, "_inspect", side_effect=[outside, project]),
            mock.patch.object(
                codex_native, "_run", side_effect=AssertionError("cache was touched")
            ),
        ):
            err = self.refused(
                "--apply", "--fingerprint", planned["fingerprint"], "--prepare-native", "codex"
            )
        self.assertIn("configured outside this project", err)

    def test_stale_fingerprint_prevents_native_preparation(self):
        self.configure()
        with mock.patch("shutil.which", side_effect=AssertionError("Codex was invoked")):
            err = self.refused("--apply", "--fingerprint", "0" * 64, "--prepare-native", "codex")
        self.assertIn("fingerprint does not match", err)

    def test_changed_fingerprint_during_preparation_preserves_the_old_binding(self):
        self.configure()
        path = self.root / ".codex/config.toml"
        original = path.read_bytes()
        planned = self.preview()
        edited = original + b"\n# A project edit during native preparation\n"
        with mock.patch("gzlite.codex_native.Preparation", autospec=True) as native:
            native.return_value.prepare.side_effect = lambda: path.write_bytes(edited)
            code, _, err = self.run_cli(
                "--apply", "--fingerprint", planned["fingerprint"], "--prepare-native", "codex"
            )
        self.assertEqual(code, 2, err)
        self.assertIn("fingerprint does not match", err)
        self.assertEqual(path.read_bytes(), edited)
        self.assertFalse((self.root / ".gzlite/migrated").exists())

    def test_failed_native_verification_rolls_back_the_binding_and_keeps_saved_copies(self):
        self.configure()
        path = self.root / ".codex/config.toml"
        original = path.read_bytes()
        locked = self.root / ".gzlite/bundle.lock.json"
        original_lock = locked.read_bytes()
        planned = self.preview()

        def discovery_fails():
            self.assertIn(REF.encode(), path.read_bytes())
            self.assertNotEqual(original_lock, locked.read_bytes())
            raise cli.AdoptionError("the pinned router was absent")

        with mock.patch("gzlite.codex_native.Preparation", autospec=True) as native:
            native.return_value.verify.side_effect = discovery_fails
            code, _, err = self.run_cli(
                "--apply", "--fingerprint", planned["fingerprint"], "--prepare-native", "codex"
            )
        self.assertEqual(code, 2, err)
        self.assertIn("rolled back", err)
        self.assertIn("the pinned router was absent", err)
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(locked.read_bytes(), original_lock)
        copies = list((self.root / ".gzlite/migrated").rglob("bundle.lock.json"))
        self.assertEqual([copy.read_bytes() for copy in copies], [original_lock])


class FreshenTests(FreshenCase):
    def test_renamed_skill_findings_preserve_project_markdown(self):
        self.configure()
        docs = self.root / "docs/playbooks"
        docs.mkdir(parents=True)
        for name in ("AGENTS.md", "CLAUDE.md", "docs/playbooks/review.md"):
            (self.root / name).write_bytes(b"Use `gzs-pythonic-pattern-detect`.\r\n")
        before = self.tree()
        planned = self.preview()
        self.assertEqual(self.tree(), before)
        applied = self.apply()
        current = self.assert_current()
        for name in ("AGENTS.md", "CLAUDE.md", "docs/playbooks/review.md"):
            for report in (planned, applied, current):
                self.assertTrue(
                    any(
                        name in text
                        and "gzs-pythonic-pattern-detect" in text
                        and "gzs-idiomatic-pattern-detect" in text
                        for text in self.texts(report)
                    ),
                    report["findings"],
                )
            self.assertEqual((self.root / name).read_bytes(), before[name])

    def test_published_0_14_0_fragment_updates_without_an_edit_copy(self):
        release = HISTORY.release_for("5cfbf9552cb6b4d1e63b582b90b3d4a9d92342b0")
        render_adopter(self.root, release, "codex")
        fragment = self.root / "AGENTS.skills-first.md"
        self.assertIn("gzs-cross-platform-python", fragment.read_text(encoding="utf-8"))
        result = self.apply()
        self.assertEqual(result["from_version"], "0.14.0")
        self.assertFalse(any(item["why"] == "edited" for item in result["replaced"]))
        self.assertFalse(fragment.exists())
        guidance = (self.root / "AGENTS-gzlite.MD").read_text(encoding="utf-8")
        self.assertNotIn("gzs-cross-platform-python", guidance)
        for new in (
            "gzs-cross-platform",
            "gzs-idiomatic-pattern-detect",
            "gzs-idiomatic-pattern-apply",
        ):
            self.assertIn(f"`{new}`", guidance)

    def test_published_0_28_2_adopter_receives_startup_check(self):
        render_adopter(self.root, tagged("0.28.2"), "codex")
        agents = self.root / "AGENTS.md"
        agents.write_text(
            agents.read_text(encoding="utf-8") + "\nKeep the project smoke command.\n",
            encoding="utf-8",
        )
        original = agents.read_bytes()
        result = self.apply()
        self.assertEqual(result["from_version"], "0.28.2")
        self.assertFalse(any(item["why"] == "edited" for item in result["replaced"]))
        self.assertEqual(agents.read_bytes(), original)
        guidance = (self.root / "AGENTS-gzlite.MD").read_text(encoding="utf-8")
        self.assertIn("\n## First check every session\n", guidance)

    def test_older_revision_freshens_managed_files_and_pins(self):
        self.configure("codex")
        old_lock = (self.root / ".gzlite/bundle.lock.json").read_bytes()
        planned = self.preview()
        self.assertEqual(planned["status"], "preview")
        written = self.written(planned)
        for name in (".codex/config.toml", ".gzlite/bundle.lock.json", "AGENTS-gzlite.MD"):
            self.assertIn(name, written)
        # Native plugins supply the update skill.
        self.assertNotIn(".agents/skills/gzl-update/SKILL.md", written)
        self.assertTrue(all(item["reason"] for item in planned["writes"]))
        # The fragment is what this release wrote at the recorded ref: not saved.
        # The lock is generated state: kept as a record, never judged as edited.
        self.assertEqual(
            planned["replaced"],
            [
                {
                    "path": ".gzlite/bundle.lock.json",
                    "saved_to": f"{SAVED}{OLD[:12]}/.gzlite/bundle.lock.json",
                    "why": "record",
                }
            ],
        )
        pins = [f for f in self.texts(planned) if "component pins move" in f]
        self.assertEqual(len(pins), 1)
        self.assertIn("1" * 40, pins[0])
        self.assertTrue(all(item["source"] for item in planned["findings"]))
        self.assertFalse([n for n in planned["next"] if n.startswith("Review each file saved")])

        result = self.apply()
        self.assertEqual(result["status"], "freshened")
        self.assertEqual(result["post_apply_status"]["status"], "configured")
        self.assertEqual(result["post_apply_status"]["pending_files"], [])
        lock = self.lock()
        self.assertEqual(
            lock["starter"],
            {"repository": cli.ORIGIN, "version": cli.template_version(), "revision": REF},
        )
        self.assertEqual(lock["components"], cli.bundle()["components"])
        config = tomllib.loads((self.root / ".codex/config.toml").read_text())
        self.assertEqual(set(config["marketplaces"]), {cli.marketplace()})
        self.assertEqual(config["marketplaces"][cli.marketplace()]["ref"], REF)
        for name in ("AGENTS-gzlite.MD", ".gzlite/bundle.lock.json"):
            self.assertEqual((self.root / name).read_bytes(), self.expected(name), name)
        # Retiring and re-adding the tables may leave a blank line; the content matches.
        self.assertEqual(config, tomllib.loads(self.expected(".codex/config.toml").decode()))
        saved = self.root / f"{SAVED}{OLD[:12]}/.gzlite/bundle.lock.json"
        self.assertEqual(saved.read_bytes(), old_lock)
        self.assertFalse((self.root / cli.STAGING_DIRECTORY).exists())

    def test_freshen_twice_after_apply_is_current_and_writes_nothing(self):
        self.configure("claude")
        self.apply()
        self.assert_current()
        self.assertEqual(cli.status(self.root)["pending_files"], [])

    def test_freshen_reports_native_discovery_as_a_separate_check(self):
        self.configure("codex")
        preview = self.preview()
        applied = self.apply()
        current = self.assert_current()
        for report in (preview, applied, current):
            with self.subTest(status=report["status"]):
                follow_up = " ".join(report["next"])
                self.assertIn("Native skill discovery requires separate verification", follow_up)
                self.assertIn("fresh session", follow_up)

    def test_unedited_claude_copy_from_015_is_retired_without_a_saved_copy(self):
        render_adopter(self.root, tagged("0.15.0"), "claude")
        name = ".claude/skills/gzl-update/SKILL.md"
        skill = self.root / name
        self.assertTrue(skill.is_file())
        planned = self.preview()
        self.assertIn(name, [item["path"] for item in planned["deletes"]])
        self.assertNotIn(name, [item["path"] for item in planned["replaced"]])
        self.apply()
        self.assertFalse(skill.parent.exists())
        self.assert_current()

    def test_freshen_from_016_preserves_adopter_python_settings(self):
        release = tagged("0.16.0")
        render_adopter(self.root, release, "claude")
        project = self.root / "pyproject.toml"
        original = b'[tool.ty.environment]\npython-version = "3.12"\n'
        project.write_bytes(original)
        self.assertEqual(self.preview()["from_version"], "0.16.0")
        self.apply()
        self.assertEqual(project.read_bytes(), original)
        config = json.loads((self.root / ".claude/settings.json").read_bytes())
        self.assertTrue(config["enabledPlugins"][f"gzlite@{cli.marketplace()}"])
        self.assertNotIn(f"gzlite@{release.marketplace}", config["enabledPlugins"])
        self.assert_current()

    def test_freshen_refuses_a_symlinked_update_skill_tree(self):
        self.current("codex")
        path = self.root / ".claude/skills/gzl-update"
        path.parent.mkdir(parents=True)
        path.symlink_to(self.base, target_is_directory=True)
        error = self.refused()
        self.assertIn(".claude/skills/gzl-update", error)
        self.assertIn("reconcile", error)
        self.assertTrue(path.is_symlink())

    def test_empty_skills_tree_is_a_reviewable_directory_only_change(self):
        self.current("claude")
        name = ".claude/skills/gzl-update"
        folder = self.root / name
        folder.mkdir(parents=True)
        planned = self.preview()
        self.assertEqual(planned["writes"], [])
        self.assertEqual(planned["deletes"], [])
        self.assertIn(name, planned["directories"])
        self.assertRegex(planned["fingerprint"] or "", r"^[0-9a-f]{64}$")
        self.apply()
        self.assertFalse(folder.exists())
        self.assert_current()

    def test_current_adopter_on_every_host_is_current(self):
        for host in ("codex", "claude", "opencode"):
            for mode in ("link", "local"):
                with self.subTest(host=host, mode=mode):
                    shutil.rmtree(self.root)
                    self.root.mkdir()
                    self.current(host, mode)
                    self.assert_current()

    def test_crlf_only_differences_count_as_current(self):
        self.current("codex")
        self.crlf()
        self.assert_current()

    def test_crlf_current_adopter_has_configured_status(self):
        self.two_hosts(REF, tuple(cli.bundle()["components"]))
        self.crlf()
        self.assert_current()
        report = cli.status(self.root)
        self.assertEqual(report["status"], "configured")
        self.assertEqual(report["hosts"], ["codex", "claude"])
        self.assertEqual(report["pending_files"], [])

    def test_crlf_older_revision_apply_has_configured_status(self):
        self.two_hosts(OLD)
        self.crlf()
        result = self.apply()
        self.assertEqual(result["post_apply_status"]["status"], "configured")
        self.assertEqual(result["post_apply_status"]["pending_files"], [])
        self.assertFalse([f for f in self.texts(result) if "post-apply status" in f])
        self.assertFalse([f for f in self.texts(result) if "differed from what" in f])
        self.assert_current()

    def test_crlf_fragment_at_an_older_revision_is_not_an_edit(self):
        self.configure("codex")
        fragment = self.root / "AGENTS-gzlite.MD"
        fragment.write_bytes(fragment.read_bytes().replace(b"\n", b"\r\n"))
        planned = self.preview()
        self.assertIn("AGENTS-gzlite.MD", self.written(planned))
        self.assertEqual([i for i in planned["replaced"] if i["why"] == "edited"], [])

    def test_older_release_retires_its_catalog(self):
        # A 0.14.0 adopter, freshened by a later release that names its own catalog.
        render_adopter(self.root, tagged("0.14.0"), "claude")
        with (
            mock.patch.object(cli, "template_version", return_value="0.14.1"),
            mock.patch.object(cli, "validate_bundle"),
        ):
            result = self.apply()
            self.assertEqual(result["post_apply_status"]["pending_files"], [])
            self.assert_current()
        data = json.loads((self.root / ".claude/settings.json").read_bytes())
        self.assertEqual(set(data["extraKnownMarketplaces"]), {"gzlite-0-14-1"})
        self.assertFalse([k for k in data["enabledPlugins"] if k.endswith("@gzlite-0-14-0")])
        self.assertEqual(self.lock()["starter"]["version"], "0.14.1")

    def test_pins_ahead_of_the_bundle_are_set_to_the_bundle(self):
        ahead = tuple(
            dict(part, revision="c" * 40) if part["name"] == "superpowers" else dict(part)
            for part in cli.bundle()["components"]
        )
        self.configure("opencode", ref=REF, parts=ahead)
        planned = self.preview()
        self.assertIn("opencode.json", self.written(planned))
        self.assertTrue([f for f in self.texts(planned) if "c" * 40 in f])
        self.apply()
        self.assertEqual(self.lock()["components"], cli.bundle()["components"])
        data, _ = document((self.root / "opencode.json").read_text())
        self.assertFalse([p for p in data["plugins"] if "c" * 40 in p])
        self.assert_current()

    def test_claude_and_codex_with_lock_host_codex_are_both_freshened(self):
        self.two_hosts(OLD)
        self.assertNotIn("host", self.lock())
        old = tagged("0.14.1").update_skill_template
        assert old is not None
        agents = self.root / ".agents/skills/gzl-update/SKILL.md"
        claude_copy = self.root / ".claude/skills/gzl-update/SKILL.md"
        for copy in (agents, claude_copy):
            copy.parent.mkdir(parents=True)
            copy.write_text(old)
        agents.write_text(old + "Local step.\n")
        planned = self.preview()
        written = self.written(planned)
        for name in (
            ".codex/config.toml",
            ".claude/settings.json",
        ):
            self.assertIn(name, written)
        self.assertEqual(
            {item["path"] for item in planned["deletes"]},
            {
                agents.relative_to(self.root).as_posix(),
                claude_copy.relative_to(self.root).as_posix(),
            },
        )
        self.apply()
        report = cli.status(self.root)
        self.assertEqual(report["hosts"], ["codex", "claude"])
        self.assertEqual(report["pending_files"], [])
        claude = json.loads((self.root / ".claude/settings.json").read_bytes())
        source = claude["extraKnownMarketplaces"][cli.marketplace()]["source"]
        self.assertEqual(source["ref"], REF)
        plugin_id = f"gzlite@{cli.marketplace()}"
        self.assertTrue(claude["enabledPlugins"][plugin_id])
        codex = tomllib.loads((self.root / ".codex/config.toml").read_text())
        self.assertTrue(codex["plugins"][plugin_id]["enabled"])
        self.assertFalse(agents.parent.exists())
        self.assertFalse(claude_copy.parent.exists())
        self.assert_current()

    def test_opencode_jsonc_is_edited_in_place(self):
        jsonc = self.root / "opencode.jsonc"
        jsonc.write_text("// Project OpenCode settings.\n{}\n")
        self.configure("opencode")
        planned = self.preview()
        self.assertIn("opencode.jsonc", self.written(planned))
        self.assertNotIn("opencode.json", self.written(planned))
        self.apply()
        self.assertFalse((self.root / "opencode.json").exists())
        text = jsonc.read_text()
        self.assertTrue(text.startswith("// Project OpenCode settings.\n"))
        data, _ = document(text)
        for part in cli.bundle()["components"]:
            if part["enabled_by_default"]:
                self.assertIn(f"git+{part['repository']}.git#{part['revision']}", data["plugins"])
        self.assert_current()

    def test_local_adr_policy_adopter_freshens(self):
        self.configure("codex", adr_policy="local")
        planned = self.preview()
        self.assertNotIn(".gzlite/architectural-decisions.md", self.written(planned))
        self.apply()
        self.assertEqual(self.lock()["adr_policy"]["mode"], "local")
        self.assert_current()


class DriftTests(FreshenCase):
    def test_freshen_refuses_a_case_variant_of_the_destination(self):
        render_adopter(self.root, tagged("0.14.1"), "codex")
        variant = self.root / "AGENTS-gzlite.md"
        variant.write_bytes(self.expected("AGENTS-gzlite.MD"))
        error = self.refused()
        self.assertIn("use the exact spelling AGENTS-gzlite.MD", error)

    def test_current_adopter_keeps_project_owned_legacy_named_file(self):
        self.current()
        old = self.root / "AGENTS.skills-first.md"
        old.write_bytes(b"Project-owned note.\n")
        report = self.preview()
        self.assertEqual(report["status"], "current")
        self.assertEqual(report["deletes"], [])
        self.assertTrue(any(old.name in finding["finding"] for finding in report["findings"]))
        self.assertEqual(old.read_bytes(), b"Project-owned note.\n")

    def test_freshen_reports_unmanaged_links_and_preserves_fenced_pointer(self):
        release = tagged("0.14.1")
        render_adopter(self.root, release, "codex")
        instructions = b"# Local rules\n\n```md\n" + release.agents_md_template.encode() + b"```\n"
        (self.root / "AGENTS.md").write_bytes(instructions)
        readme = b"See [previous guidance](AGENTS.skills-first.md).\n"
        (self.root / "README.md").write_bytes(readme)
        report = self.apply()
        self.assertTrue(any("README.md" in entry["finding"] for entry in report["findings"]))
        self.assertEqual((self.root / "AGENTS.md").read_bytes(), instructions)
        self.assertEqual((self.root / "README.md").read_bytes(), readme)

    def test_freshen_renames_edited_legacy_fragment_and_preserves_copy(self):
        release = tagged("0.14.0")
        render_adopter(self.root, release, "codex")
        old = self.root / "AGENTS.skills-first.md"
        edited = old.read_bytes() + b"\nLocal amendment.\r\n"
        old.write_bytes(edited)
        preview = self.preview()
        self.assertTrue(old.exists())
        self.assertIn(old.name, [item["path"] for item in preview["deletes"]])
        self.apply()
        self.assertFalse(old.exists())
        self.assertTrue((self.root / "AGENTS-gzlite.MD").is_file())
        self.assertEqual(
            (self.root / f"{SAVED}{release.revision[:12]}/{old.name}").read_bytes(), edited
        )
        self.assertEqual(self.preview()["status"], "current")

    def test_freshen_refuses_a_different_fragment_destination(self):
        render_adopter(self.root, tagged("0.14.0"), "codex")
        (self.root / "AGENTS-gzlite.MD").write_text("Existing file.\n")
        before = self.tree()
        code, _, error = self.run_cli()
        self.assertEqual(code, 2, error)
        self.assertIn("AGENTS-gzlite.MD", error)
        self.assertEqual(self.tree(), before)

    def test_edited_fragment_is_replaced_and_saved(self):
        self.current("codex")
        fragment = self.root / "AGENTS-gzlite.MD"
        edited = fragment.read_bytes() + b"\nLocal rule added by hand.\n"
        fragment.write_bytes(edited)
        planned = self.preview()
        saved = f"{SAVED}{REF[:12]}/AGENTS-gzlite.MD"
        self.assertEqual(
            planned["replaced"],
            [{"path": "AGENTS-gzlite.MD", "saved_to": saved, "why": "edited"}],
        )
        self.assertTrue([n for n in planned["next"] if n.startswith("Review each file saved")])
        self.apply()
        self.assertEqual((self.root / saved).read_bytes(), edited)
        self.assertEqual(fragment.read_bytes(), self.expected("AGENTS-gzlite.MD"))
        self.assert_current()

    def test_edited_fragment_at_an_older_revision_is_saved_under_that_revision(self):
        self.configure("codex")
        fragment = self.root / "AGENTS-gzlite.MD"
        fragment.write_bytes(fragment.read_bytes() + b"Local rule.\n")
        planned = self.preview()
        self.assertIn(
            {
                "path": "AGENTS-gzlite.MD",
                "saved_to": f"{SAVED}{OLD[:12]}/AGENTS-gzlite.MD",
                "why": "edited",
            },
            planned["replaced"],
        )

    def test_edited_update_skill_is_saved(self):
        self.current("claude")
        skill = self.root / ".claude/skills/gzl-update/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("# Edited update skill\n\nLocal step.\n")
        planned = self.preview()
        saved = f"{SAVED}{REF[:12]}/.claude/skills/gzl-update/SKILL.md"
        self.assertIn(
            {"path": ".claude/skills/gzl-update/SKILL.md", "saved_to": saved, "why": "edited"},
            planned["replaced"],
        )
        self.apply()
        self.assertTrue((self.root / saved).read_text().endswith("Local step.\n"))
        self.assertFalse(skill.parent.exists())

    def test_different_existing_saved_copy_is_refused(self):
        self.current("codex")
        fragment = self.root / "AGENTS-gzlite.MD"
        fragment.write_bytes(fragment.read_bytes() + b"Local rule.\n")
        saved = self.root / f"{SAVED}{REF[:12]}/AGENTS-gzlite.MD"
        saved.parent.mkdir(parents=True)
        saved.write_text("an earlier copy\n")
        self.assertIn("already holds a different saved copy", self.refused())

    def test_snapshot_from_history_proves_an_untouched_fragment(self):
        # A 0.13.0 adopter whose state folder was moved to .gzlite/ by hand: the
        # recorded revision is in the history, so its own fragment is untouched.
        release = tagged("0.13.0")
        render_adopter(self.root, release, "codex")
        shutil.move(self.root / ".gz-starter", self.root / ".gzlite")
        planned = self.preview()
        self.assertIn("AGENTS-gzlite.MD", self.written(planned))
        self.assertEqual([i for i in planned["replaced"] if i["why"] == "edited"], [])
        self.apply()
        self.assertEqual(
            (self.root / "AGENTS-gzlite.MD").read_bytes(),
            self.expected("AGENTS-gzlite.MD"),
        )

    def test_published_020_and_021_snapshots_preserve_clean_adopters(self):
        for version in ("0.20.0", "0.20.1", "0.20.2", "0.21.0"):
            with self.subTest(version=version), tempfile.TemporaryDirectory() as directory:
                root = Path(directory).resolve()
                render_adopter(root, tagged(version), "codex")
                code, out, err = self.run_cli(root=root)
                self.assertEqual(code, 0, err)
                planned = json.loads(out)
                self.assertIn("AGENTS-gzlite.MD", self.written(planned))
                self.assertEqual([i for i in planned["replaced"] if i["why"] == "edited"], [])


class DoctrineTests(FreshenCase):
    def test_project_owned_ci_is_preserved_and_distinct_from_canonical_recipe(self):
        self.current("codex")
        (self.root / "pyproject.toml").write_text('[project]\nname = "fixture"\n')
        workflow = self.root / ".github/workflows/project-python.yml"
        workflow.parent.mkdir(parents=True)
        workflow.write_text(
            "jobs: {checks: {steps: [{run: uv run --locked pre-commit run --all-files}]}}\n"
        )
        planned = self.assert_current()
        finding = next(f["finding"] for f in planned["findings"] if WORKFLOW in f["finding"])
        self.assertIn("canonical GZ Lite CI recipe", finding)
        self.assertIn("macOS/Linux", finding)
        self.assertIn("Hosted results need separate evidence", finding)

    def test_python_project_without_verification_workflow_gets_a_finding(self):
        self.current("codex")
        (self.root / "pyproject.toml").write_text('[project]\nname = "fixture"\n')
        planned = self.assert_current()
        doctrine = [f for f in planned["findings"] if f["source"] == ADR_0003]
        self.assertEqual(len(doctrine), 1)
        self.assertIn(WORKFLOW, doctrine[0]["finding"])
        self.assertTrue((CHECKOUT / ADR_0003).is_file())

    def test_workflow_present_or_no_python_means_no_finding(self):
        self.current("codex")
        self.assertFalse([f for f in self.preview()["findings"] if f["source"] == ADR_0003])
        (self.root / "pyproject.toml").write_text('[project]\nname = "fixture"\n')
        workflow = self.root / WORKFLOW
        workflow.parent.mkdir(parents=True)
        workflow.write_text("name: verify\n")
        self.assertFalse([f for f in self.preview()["findings"] if f["source"] == ADR_0003])

    def test_stale_verification_pin_is_a_finding_not_a_write(self):
        self.configure("codex")
        pyproject = self.root / "pyproject.toml"
        pyproject.write_text(PYPROJECT.format(sha=OLD))
        planned = self.preview()
        pins = [
            f["finding"]
            for f in planned["findings"]
            if f["source"] == ADR_0003 and "gzlite[verification]" in f["finding"]
        ]
        self.assertEqual(len(pins), 1)
        self.assertIn(OLD, pins[0])
        self.assertIn(REF, pins[0])
        self.assertIn("uv lock", pins[0])
        self.assertNotIn("pyproject.toml", self.written(planned))
        self.apply()
        self.assertEqual(pyproject.read_text(), PYPROJECT.format(sha=OLD))

    def test_matching_verification_pin_gives_no_finding(self):
        self.current("codex")
        (self.root / "pyproject.toml").write_text(PYPROJECT.format(sha=REF))
        workflow = self.root / WORKFLOW
        workflow.parent.mkdir(parents=True)
        workflow.write_text("name: verify\n")
        planned = self.assert_current()
        self.assertFalse([f for f in planned["findings"] if f["source"] == ADR_0003])

    def test_findings_never_cause_writes(self):
        self.configure("codex")
        (self.root / "pyproject.toml").write_text('[project]\nname = "fixture"\n')
        planned = self.preview()
        self.assertTrue([f for f in planned["findings"] if f["source"] == ADR_0003])
        self.assertNotIn(WORKFLOW, self.written(planned))
        self.apply()
        self.assertFalse((self.root / WORKFLOW).exists())

    def test_findings_are_fingerprinted(self):
        self.configure("codex")
        (self.root / "pyproject.toml").write_text('[project]\nname = "fixture"\n')
        planned = self.preview()
        workflow = self.root / WORKFLOW
        workflow.parent.mkdir(parents=True)
        workflow.write_text("name: verify\n")
        self.assertNotEqual(self.preview()["fingerprint"], planned["fingerprint"])
        self.assertIn(
            "fingerprint", self.refused("--apply", "--fingerprint", planned["fingerprint"])
        )


class FingerprintTests(FreshenCase):
    def setUp(self):
        super().setUp()
        self.configure("claude")

    def test_preview_twice_is_byte_identical_and_writes_nothing(self):
        before = self.tree()
        first, second = self.run_cli(), self.run_cli()
        self.assertEqual(first[0], 0, first[2])
        self.assertEqual(first, second)
        self.assertEqual(self.tree(), before)
        self.assertRegex(json.loads(first[1])["fingerprint"], r"\A[0-9a-f]{64}\Z")

    def test_wrong_fingerprint_exits_2_and_writes_nothing(self):
        self.assertIn("fingerprint", self.refused("--apply", "--fingerprint", "0" * 64))

    def test_apply_requires_a_fingerprint(self):
        self.refused("--apply")
        self.refused("--apply", "--fingerprint", "not-hex")

    def test_changed_input_invalidates_the_fingerprint(self):
        planned = self.preview()
        fragment = self.root / "AGENTS-gzlite.MD"
        fragment.write_bytes(fragment.read_bytes().replace(b"\n", b"\r\n"))
        self.refused("--apply", "--fingerprint", planned["fingerprint"])


class ApplyFailureTests(FreshenCase):
    def test_lost_matching_backup_preserves_edited_legacy_fragment(self):
        release = tagged("0.14.1")
        render_adopter(self.root, release, "codex")
        old = self.root / "AGENTS.skills-first.md"
        edited = old.read_bytes() + b"Keep this amendment.\n"
        old.write_bytes(edited)
        backup = self.root / f"{SAVED}{release.revision[:12]}" / old.name
        backup.parent.mkdir(parents=True)
        backup.write_bytes(edited)
        planned = self.preview()
        self.assertNotIn(backup.relative_to(self.root).as_posix(), self.written(planned))
        write = cli._write_candidate

        def lose_backup(path, payload, current):
            backup.unlink(missing_ok=True)
            return write(path, payload, current)

        with mock.patch.object(cli, "_write_candidate", side_effect=lose_backup):
            code, _, error = self.run_cli("--apply", "--fingerprint", planned["fingerprint"])
        self.assertEqual(code, 2, error)
        self.assertIn("rolled back", error)
        self.assertEqual(old.read_bytes(), edited)

    def test_lost_matching_destination_rolls_back_legacy_fragment_removal(self):
        release = tagged("0.14.1")
        render_adopter(self.root, release, "codex")
        old = self.root / "AGENTS.skills-first.md"
        original = old.read_bytes()
        destination = self.root / "AGENTS-gzlite.MD"
        destination.write_bytes(self.expected(destination.name))
        planned = self.preview()
        self.assertNotIn(destination.name, self.written(planned))
        write = cli._write_candidate

        def lose_destination(path, payload, current):
            destination.unlink(missing_ok=True)
            return write(path, payload, current)

        with mock.patch.object(cli, "_write_candidate", side_effect=lose_destination):
            code, _, error = self.run_cli("--apply", "--fingerprint", planned["fingerprint"])
        self.assertEqual(code, 2, error)
        self.assertIn("rolled back", error)
        self.assertEqual(old.read_bytes(), original)
        self.assertEqual(self.lock()["starter"]["revision"], release.revision)

    def test_failure_during_apply_rolls_everything_back(self):
        self.configure("codex")
        fragment = self.root / "AGENTS-gzlite.MD"
        fragment.write_bytes(fragment.read_bytes() + b"Local rule.\n")
        planned = self.preview()
        before = self.tree()
        real = cli._write_candidate
        targets: list[Path] = []

        def fail_second_target(path, payload, current):
            # Saved copies come first; fail once a project file was already replaced.
            if SAVED not in path.as_posix():
                targets.append(path)
                if len(targets) == 2:
                    raise OSError("fixture failure")
            return real(path, payload, current)

        with mock.patch.object(cli, "_write_candidate", side_effect=fail_second_target):
            code, _, err = self.run_cli("--apply", "--fingerprint", planned["fingerprint"])
        self.assertEqual(code, 2, err)
        self.assertIn("rolled back", err)
        after = self.tree()
        kept = {name: after.pop(name) for name in list(after) if name.startswith(SAVED)}
        self.assertEqual(after, before)
        self.assertEqual(
            set(kept),
            {
                f"{SAVED}{OLD[:12]}/.gzlite/bundle.lock.json",
                f"{SAVED}{OLD[:12]}/AGENTS-gzlite.MD",
            },
        )
        self.assertFalse((self.root / cli.STAGING_DIRECTORY).exists())
        # A retry plans again around the kept copies and succeeds.
        self.assertEqual(self.apply()["status"], "freshened")
        self.assert_current()

    def test_failing_status_after_apply_is_a_finding(self):
        self.configure("claude")
        planned = self.preview()
        with mock.patch.object(cli, "status", side_effect=cli.AdoptionError("fixture")):
            code, out, err = self.run_cli("--apply", "--fingerprint", planned["fingerprint"])
        self.assertEqual(code, 0, err)
        result = json.loads(out)
        self.assertEqual(result["status"], "freshened")
        self.assertEqual(result["post_apply_status"]["status"], "unavailable")
        self.assertIn(
            {"finding": "post-apply status could not run: fixture", "source": SPEC},
            result["findings"],
        )
        self.assertEqual(self.lock()["starter"]["revision"], REF)


class MigrateThenFreshenTests(FreshenCase):
    def migrate(self, *args: str) -> dict[str, Any]:
        out, err = io.StringIO(), io.StringIO()
        argv = ["migrate", "--project", str(self.root), "--starter-ref", REF, *args]
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(cli.main(argv), 0, err.getvalue())
        return json.loads(out.getvalue())

    def test_migrated_adopter_is_current(self):
        render_adopter(self.root, tagged("0.13.0"), "claude")
        planned = self.migrate()
        applied = self.migrate("--apply", "--fingerprint", planned["fingerprint"])
        self.assertEqual(applied["status"], "migrated")
        freshened = self.assert_current()
        self.assertEqual(freshened["findings"], [])
        self.assertEqual(freshened["hosts"], ["claude"])


class RefusalTests(FreshenCase):
    def test_legacy_state_names_migrate(self):
        render_adopter(self.root, tagged("0.13.0"), "codex")
        self.assertIn("gzlite migrate", self.refused())

    def test_project_without_gzlite_adoption(self):
        self.assertIn("gzlite configure", self.refused())

    def test_non_empty_staging_is_refused(self):
        self.current("codex")
        staging = self.root / cli.STAGING_DIRECTORY
        staging.mkdir()
        (staging / "left.txt").write_text("left\n")
        self.assertIn("staging", self.refused())

    def test_unparseable_lock(self):
        self.current("codex")
        (self.root / ".gzlite/bundle.lock.json").write_text("{not json\n")
        self.refused()

    def test_moving_starter_ref(self):
        self.current("codex")
        before = self.tree()
        code, _, err = self.run_cli()
        self.assertEqual(code, 0, err)
        out, err_stream = io.StringIO(), io.StringIO()
        argv = ["freshen", "--project", str(self.root), "--starter-ref", "main"]
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err_stream):
            self.assertEqual(cli.main(argv), 2)
        self.assertIn("full", err_stream.getvalue())
        self.assertEqual(self.tree(), before)

    def test_gzkit_project(self):
        self.current("codex")
        (self.root / ".gzkit").mkdir()
        self.refused()

    def test_path_with_a_space(self):
        spaced = self.base / "with space"
        spaced.mkdir()
        self.refused(root=spaced)


if __name__ == "__main__":
    unittest.main()
