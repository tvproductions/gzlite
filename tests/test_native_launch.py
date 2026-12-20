"""Verify the OpenCode duplicate-ID workaround keeps configuration project-owned."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gzlite import cli, native_launch
from gzlite.native_launch import launch
from gzlite.paths import ADOPTER_FRAGMENT


class NativeLaunchTests(unittest.TestCase):
    def test_project_instructions_are_loaded_with_project_discovery_disabled(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            custom = str(root / "project-rules.md")
            host_file = root / "opencode.json"
            original = json.dumps({"instructions": [ADOPTER_FRAGMENT, custom]})
            host_file.write_text(original)
            (root / "AGENTS.md").write_text("# Project rules\n")
            (root / ADOPTER_FRAGMENT).write_text("# Adopter routing\n")
            with (
                mock.patch.dict("os.environ", {"OPENCODE_CONFIG_DIR": str(root / "unused")}),
                mock.patch("gzlite.native_launch.subprocess.run") as run,
            ):
                run.return_value.returncode = 0
                self.assertEqual(launch(root, ["run", "handoff"]), 0)

            env = run.call_args.kwargs["env"]
            effective = json.loads(env["OPENCODE_CONFIG_CONTENT"])
            self.assertEqual(env["OPENCODE_CONFIG_PROJECT_DISABLE"], "true")
            self.assertEqual(
                effective["instructions"],
                [str(root / "AGENTS.md"), str(root / ADOPTER_FRAGMENT), custom],
            )
            self.assertEqual(host_file.read_text(), original)

    def test_user_preferences_survive_but_inherited_plugin_sources_do_not(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            project, user = root / "project", root / "user"
            project.mkdir()
            user.mkdir()
            (project / "opencode.json").write_text(json.dumps({"plugins": ["fixture-local"]}))
            (project / ".agents/skills").mkdir(parents=True)
            original = json.dumps(
                {
                    "model": "fixture",
                    "plugins": ["fixture-global"],
                    "permissions": [{"action": "fixture", "effect": "deny"}],
                }
            )
            (user / "opencode.json").write_text(original)
            with (
                mock.patch.dict("os.environ", {"OPENCODE_CONFIG_DIR": str(user)}),
                mock.patch("gzlite.native_launch.subprocess.run") as run,
            ):
                run.return_value.returncode = 0
                self.assertEqual(launch(project, ["api", "plugin.list"]), 0)
            env = run.call_args.kwargs["env"]
            effective = json.loads(env["OPENCODE_CONFIG_CONTENT"])
            self.assertEqual(effective["plugins"], ["fixture-local"])
            self.assertEqual(effective["model"], "fixture")
            self.assertEqual(effective["permissions"][0]["effect"], "deny")
            self.assertIn(str(project / ".agents/skills"), effective["skills"])
            self.assertIn(str(cli.HERE / "plugins/gzlite/skills"), effective["skills"])
            self.assertEqual(env["OPENCODE_CONFIG_PROJECT_DISABLE"], "true")
            self.assertEqual(env["OPENCODE_CONFIG_DIR"], str(project / ".opencode"))
            self.assertIn("--standalone", run.call_args.args[0])
            self.assertEqual((user / "opencode.json").read_text(), original)

    def test_spaced_resource_path_is_reported_and_launch_continues(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "opencode.json").write_text('{"plugins": []}')
            resources = root / "installed resources"
            (resources / "plugins/gzlite/skills").mkdir(parents=True)
            errors = io.StringIO()
            with (
                mock.patch.object(native_launch, "HERE", resources),
                mock.patch.dict("os.environ", {"OPENCODE_CONFIG_DIR": str(root / "unused")}),
                mock.patch("gzlite.native_launch.subprocess.run") as run,
                contextlib.redirect_stderr(errors),
            ):
                run.return_value.returncode = 0
                self.assertEqual(launch(root, ["api", "skill.list"]), 0)
            effective = json.loads(run.call_args.kwargs["env"]["OPENCODE_CONFIG_CONTENT"])
            self.assertEqual(effective.get("skills", []), [])
            self.assertIn("gzl-update", errors.getvalue())
            self.assertIn("spaces", errors.getvalue())

    def test_earlier_project_copy_blocks_packaged_discovery(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "opencode.json").write_text('{"plugins": []}')
            copy = root / ".agents/skills/gzl-update/SKILL.md"
            copy.parent.mkdir(parents=True)
            copy.write_text("# Earlier managed skill\n")
            with (
                mock.patch.dict("os.environ", {"OPENCODE_CONFIG_DIR": str(root / "unused")}),
                mock.patch("gzlite.native_launch.subprocess.run") as run,
                self.assertRaisesRegex(ValueError, "gzl-update.*freshen"),
            ):
                launch(root, ["api", "skill.list"])
            run.assert_not_called()
            self.assertEqual(copy.read_text(), "# Earlier managed skill\n")

    def test_publisher_alias_to_same_plugin_skill_can_launch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "opencode.json").write_text('{"plugins": []}')
            alias = root / ".agents/skills/gzl-update"
            alias.parent.mkdir(parents=True)
            alias.symlink_to(
                cli.HERE / "plugins/gzlite/skills/gzl-update", target_is_directory=True
            )
            with (
                mock.patch.dict("os.environ", {"OPENCODE_CONFIG_DIR": str(root / "unused")}),
                mock.patch("gzlite.native_launch.subprocess.run") as run,
            ):
                run.return_value.returncode = 0
                self.assertEqual(launch(root, ["api", "skill.list"]), 0)
            run.assert_called_once()

    def test_global_mutations_and_shared_server_attachment_are_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "opencode.json").write_text('{"plugins": []}')
            for args in (
                ["plugin", "add", "fixture"],
                ["plugin", "remove", "fixture"],
                ["service", "restart"],
                ["--print-logs", "service", "restart"],
                ["--print-logs", "plugin", "add", "fixture"],
                ["--server", "http://example.invalid"],
            ):
                with self.subTest(args=args), self.assertRaises(ValueError):
                    launch(root, args)


if __name__ == "__main__":
    unittest.main()
