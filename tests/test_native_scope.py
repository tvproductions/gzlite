"""Verify brownfield scope repair preserves global state and project authorities."""

import json
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

from fixtures_adopters import assume_published_release

from gzlite import cli as starter
from gzlite.native import HOST_PATHS

REF = "b" * 40


class NativeScopeTests(unittest.TestCase):
    def setUp(self):
        assume_published_release(self)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def test_codex_suppresses_inherited_duplicates_only_in_project(self):
        inherited = {"plugins": {"gz-skills@gz-skills": {"enabled": True}}}
        snapshot = json.dumps(inherited)
        path = self.root / ".codex/config.toml"
        path.parent.mkdir()
        path.write_bytes(b'# Keep caf\xc3\xa9\r\nmodel = "fixture"\r\n')
        with mock.patch.object(starter, "_inherited_plugins", return_value=inherited):
            preview = starter.localize(self.root, REF, host="codex")
            self.assertEqual(preview["writes"], [".codex/config.toml"])
            self.assertNotIn("gz-skills", path.read_text())
            starter.localize(self.root, REF, host="codex", apply=True)
            after = path.read_bytes()
            self.assertTrue(after.startswith(b'# Keep caf\xc3\xa9\r\nmodel = "fixture"\r\n'))
            plugins = tomllib.loads(after.decode())["plugins"]
            self.assertIs(plugins["gz-skills@gz-skills"]["enabled"], False)
            self.assertIs(plugins[f"gz-skills@{starter.marketplace()}"]["enabled"], True)
            self.assertEqual(starter.localize(self.root, REF, host="codex")["writes"], [])
        self.assertEqual(json.dumps(inherited), snapshot)
        self.assertFalse((self.root / ".gzlite/bundle.lock.json").exists())

    def test_codex_repairs_local_boolean_without_losing_other_tables_or_pin(self):
        path = self.root / ".codex/config.toml"
        path.parent.mkdir()
        catalog = starter.marketplace()
        path.write_text(
            f'[plugins."gz-skills@{catalog}"]\nenabled = false # Repair me\n'
            f'[marketplaces.{catalog}]\nsource_type = "git"\n'
            'source = "https://example.invalid/reviewed.git"\nref = "old-selection"\n'
            "[fixture]\nkeep = true\n"
        )
        with mock.patch.object(starter, "_inherited_plugins", return_value={}):
            starter.localize(self.root, REF, host="codex", apply=True)
        data = tomllib.loads(path.read_text())
        self.assertTrue(data["plugins"][f"gz-skills@{catalog}"]["enabled"])
        self.assertEqual(data["marketplaces"][catalog]["ref"], "old-selection")
        self.assertTrue(data["fixture"]["keep"])
        self.assertIn("# Repair me", path.read_text())

    def test_localize_refuses_invalid_recorded_activation_without_writes(self):
        with mock.patch.object(starter, "_inherited_plugins", return_value={}):
            starter.configure(self.root, REF, host="claude", apply=True)
            lock = self.root / ".gzlite/bundle.lock.json"
            recorded = json.loads(lock.read_bytes())
            recorded["components"][0]["enabled_by_default"] = "yes"
            lock.write_text(json.dumps(recorded), encoding="utf-8")
            config = self.root / ".claude/settings.json"
            before = (lock.read_bytes(), config.read_bytes())
            with self.assertRaisesRegex(starter.AdoptionError, "boolean default activation"):
                starter.localize(self.root, REF, host="claude", apply=True)
            self.assertEqual((lock.read_bytes(), config.read_bytes()), before)

    def test_codex_missing_newline_and_multiline_values_do_not_corrupt_repair(self):
        plugin = f"gz-skills@{starter.marketplace()}"
        header = f'[plugins."{plugin}"]'
        for original in (header, header + '\nnotes = """\nenabled = false\n"""\nenabled = false'):
            with self.subTest(original=original):
                path = self.root / ".codex/config.toml"
                path.parent.mkdir(exist_ok=True)
                path.write_text(original)
                before = tomllib.loads(original)["plugins"][plugin]
                with mock.patch.object(starter, "_inherited_plugins", return_value={}):
                    starter.localize(self.root, REF, host="codex", apply=True)
                after = tomllib.loads(path.read_text())["plugins"][plugin]
                self.assertIs(after["enabled"], True)
                if "notes" in before:
                    self.assertEqual(after["notes"], before["notes"])

    def test_claude_repairs_both_project_layers_without_altering_user_state(self):
        inherited = {"enabledPlugins": {"gz-skills@gz-skills": True}}
        for name in ("settings.json", "settings.local.json"):
            path = self.root / ".claude" / name
            path.parent.mkdir(exist_ok=True)
            path.write_text(
                json.dumps(
                    {
                        "fixture": name,
                        "enabledPlugins": {
                            "gz-skills@gz-skills": True,
                            f"gz-skills@{starter.marketplace()}": False,
                        },
                    }
                )
            )
        with mock.patch.object(starter, "_inherited_plugins", return_value=inherited):
            starter.localize(self.root, REF, host="claude", apply=True)
            self.assertEqual(starter.localize(self.root, REF, host="claude")["writes"], [])
        for name in ("settings.json", "settings.local.json"):
            data = json.loads((self.root / ".claude" / name).read_bytes())
            self.assertEqual(data["fixture"], name)
            self.assertIs(data["enabledPlugins"]["gz-skills@gz-skills"], False)
            self.assertIs(data["enabledPlugins"][f"gz-skills@{starter.marketplace()}"], True)
        self.assertIs(inherited["enabledPlugins"]["gz-skills@gz-skills"], True)

    def test_scope_repair_enables_starter_plugin_only_when_it_is_in_the_pinned_catalog(self):
        with mock.patch.object(starter, "_inherited_plugins", return_value={}):
            starter.configure(self.root, REF, host="claude", apply=True)
            project = self.root / ".claude/settings.json"
            lock = self.root / ".gzlite/bundle.lock.json"
            original_lock = lock.read_bytes()
            plugin_id = f"gzlite@{starter.marketplace()}"
            for has_plugin in (True, False):
                with self.subTest(has_plugin=has_plugin):
                    settings = json.loads(project.read_bytes())
                    settings["enabledPlugins"].pop(plugin_id, None)
                    project.write_text(json.dumps(settings))
                    tagged_bundle = starter.bundle()
                    if not has_plugin:
                        tagged_bundle.pop("starter_plugins")
                    with mock.patch.object(
                        starter, "require_tagged_release", return_value=tagged_bundle
                    ):
                        starter.localize(self.root, REF, host="claude", apply=True)
                    enabled = json.loads(project.read_bytes())["enabledPlugins"]
                    self.assertEqual(plugin_id in enabled, has_plugin)
                    self.assertEqual(lock.read_bytes(), original_lock)

    def test_native_scope_repair_blocks_a_copy_only_for_catalogs_with_the_starter_plugin(self):
        skill = self.root / ".claude/skills/gzl-update/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("# Earlier managed skill\n")
        config = self.root / ".claude/settings.json"
        with mock.patch.object(starter, "_inherited_plugins", return_value={}):
            for apply in (False, True):
                with (
                    self.subTest(apply=apply),
                    self.assertRaisesRegex(starter.AdoptionError, "gzl-update.*freshen"),
                ):
                    starter.localize(self.root, REF, host="claude", apply=apply)
                self.assertFalse(config.exists())
                self.assertEqual(skill.read_text(), "# Earlier managed skill\n")
            historical = starter.bundle()
            historical.pop("starter_plugins")
            with mock.patch.object(starter, "require_tagged_release", return_value=historical):
                starter.localize(self.root, REF, host="claude", apply=True)
            self.assertNotIn(f"gzlite@{starter.marketplace()}", config.read_text())
            self.assertEqual(skill.read_text(), "# Earlier managed skill\n")

    def test_scope_repair_preserves_adopted_component_versions_and_lock_bytes(self):
        starter.configure(self.root, REF, host="opencode", apply=True)
        path = self.root / ".gzlite/bundle.lock.json"
        lock = json.loads(path.read_bytes())
        part = next(p for p in lock["components"] if p["name"] == "gz-skills")
        part["revision"] = "c" * 40
        path.write_text(json.dumps(lock, indent=2) + "\n")
        original = path.read_bytes()
        starter.localize(self.root, REF, host="opencode", apply=True)
        config = json.loads((self.root / "opencode.json").read_bytes())
        self.assertIn(
            "git+https://github.com/tvproductions/gz-skills.git#" + "c" * 40, config["plugins"]
        )
        self.assertEqual(path.read_bytes(), original)

    def test_opencode_preserves_unrelated_plugins_and_orders_local_overrides(self):
        path = self.root / "opencode.json"
        path.write_text(json.dumps({"plugins": ["superpowers-helper@1.0.0"], "fixture": True}))
        starter.localize(self.root, REF, host="opencode", apply=True)
        config = json.loads(path.read_bytes())
        self.assertTrue(config["fixture"])
        self.assertEqual(config["plugins"][0], "superpowers-helper@1.0.0")
        self.assertIn("-gz-skills", config["plugins"])
        self.assertTrue(config["plugins"][-1].startswith("git+https://github.com/tvproductions/"))

    def test_each_scope_repair_stays_within_the_selected_project(self):
        for host in HOST_PATHS:
            with self.subTest(host=host), tempfile.TemporaryDirectory() as directory:
                root = Path(directory).resolve()
                with (
                    mock.patch.object(starter, "_inherited_plugins", return_value={}),
                    mock.patch.object(starter.subprocess, "run") as commands,
                ):
                    starter.localize(root, REF, host=host, apply=True)
                    commands.assert_not_called()
                files = [p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()]
                self.assertEqual(files, [HOST_PATHS[host]])

    def test_jsonc_scope_repair_keeps_comments_strings_and_nested_fields(self):
        path = self.root / "opencode.jsonc"
        original = (
            "{ // Keep project rationale\n"
            ' "fixture": {"plugins": ["unrelated"], "text": "https://example.invalid/a,}//b"},\n'
            ' "plugins": [], /* Keep this explanation */\n}\n'
        )
        path.write_text(original)
        starter.localize(self.root, REF, host="opencode", apply=True)
        after = path.read_text()
        self.assertIn("// Keep project rationale", after)
        self.assertIn("/* Keep this explanation */", after)
        self.assertIn(
            '"fixture": {"plugins": ["unrelated"], "text": "https://example.invalid/a,}//b"}', after
        )
        self.assertEqual(starter.localize(self.root, REF, host="opencode")["writes"], [])
        self.assertFalse((self.root / "opencode.json").exists())


if __name__ == "__main__":
    unittest.main()
