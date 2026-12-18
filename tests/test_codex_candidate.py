"""Exercise checkout-local reconciliation without using a real Codex profile."""

import json
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

from gzlite import cli, codex_candidate, codex_native, releases


def selection(name: str, pin: str) -> bytes:
    return f"""[marketplaces."{name}"] # selected
source_type = "git"
source = "https://github.com/tvproductions/gzlite.git"
ref = "{pin * 40}" # retained

[plugins."gzlite@{name}"]
enabled = true
[plugins."superpowers@{name}"]
enabled = true
[plugins."gz-skills@{name}"]
enabled = true
[plugins."superpowers-backplane@{name}"]
enabled = false
""".encode()


OLD = selection("gzlite-0-18-0", "a")
NEW = selection("gzlite-0-19-0", "b")
DISABLE = b'[plugins."gz-skills@other"]\nenabled = false\n'


class CandidateTests(unittest.TestCase):
    def test_local_settings_and_comments_survive_the_pin_and_model_change(self):
        private = b'# gzlite-0-18-0\n[example]\nprivate = "gzlite-0-18-0"\n'
        before = b'model = "old" # private\n'
        local = (before + OLD + private + DISABLE).replace(b"\n", b"\r\n")
        desired = b'model = "new"\n' + NEW
        expected = b'model = "new" # private\n' + NEW + private + DISABLE
        self.assertEqual(
            codex_candidate.candidate(before + OLD, local, desired),
            expected.replace(b"\n", b"\r\n"),
        )

    def test_conflicting_settings_and_local_disables_block_rollover(self):
        for local in (
            OLD.replace(b"true", b"false", 1),
            OLD + b'[plugins."gz-skills@gzlite-0-19-0"]\nenabled=false\n',
            b'model = "private"\n' + OLD,
        ):
            with self.subTest(local=local), self.assertRaises(cli.AdoptionError):
                codex_candidate.candidate(OLD, local, b'model = "new"\n' + NEW)

    def test_non_boolean_activation_is_rejected(self):
        with self.assertRaises(cli.AdoptionError):
            codex_candidate.bootstrap(NEW.replace(b"true", b"1"))

    def test_incoming_commands_are_never_implicitly_applied(self):
        extra = b'[mcp_servers.example]\ncommand = "private"\n'
        self.assertEqual(
            codex_candidate.candidate(OLD + extra, OLD + extra, NEW + extra), NEW + extra
        )
        for args in ((OLD, OLD, NEW + extra), (OLD, OLD, NEW + DISABLE.replace(b"false", b"true"))):
            with self.assertRaises(cli.AdoptionError):
                codex_candidate.candidate(*args)
        self.assertEqual(codex_candidate.bootstrap(NEW + DISABLE), NEW + DISABLE)
        with self.assertRaises(cli.AdoptionError):
            codex_candidate.bootstrap(NEW + extra)


class PreparationTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.root = self.home / "checkout"
        self.root.mkdir()
        (self.root / ".codex").mkdir()
        self.config = self.root / ".codex/config.toml"
        self.config.write_bytes(OLD)
        self.enterContext(mock.patch("shutil.which", return_value="codex"))

    def test_offline_release_verification_does_not_switch(self):
        with (
            mock.patch.object(cli, "tagged_release", side_effect=releases.ReleaseError("offline")),
            self.assertRaises(cli.AdoptionError),
            codex_candidate.prepared(self.root, NEW),
        ):
            self.fail("unexpected switch")
        self.assertEqual(self.config.read_bytes(), OLD)

    def _profile_installations(self, bundle, name, snapshot):
        cache = self.home / "plugins/cache" / name
        installed = []
        expected = set()
        for part in bundle["components"] + bundle["starter_plugins"]:
            plugin = part["name"]
            version = part.get("release", "0.19.0").removeprefix("v")
            location = cache / plugin / version
            location.mkdir(parents=True)
            if "release" in part:
                source = {"source": "git", "ref": part["revision"], "url": part["repository"]}
            else:
                source = {"source": "local", "path": str(snapshot / part["source"])}
            enabled = part["enabled_by_default"]
            installed.append(
                dict(
                    name=plugin,
                    pluginId=f"{plugin}@{name}",
                    installed=True,
                    enabled=enabled,
                    version=version,
                    source=source,
                )
            )
            if enabled:
                expected.add((f"{plugin}:check", location / "skills/check/SKILL.md"))
        return installed, expected

    def _profile_discovery(self, cwd, overrides, expected, *, duplicate, inherited, prior, extra):
        if not cwd.is_relative_to(self.root):
            external = {"plugins": {"gz-skills@other": {"enabled": True}}} if inherited else {}
            if prior:
                external = {"plugins": {"gzlite@gzlite-0-18-0": {"enabled": True}}}
            return codex_native.Discovery(self.home, external, [], frozenset())
        layer = {"name": {"type": "project", "dotCodexFolder": str(self.root / ".codex")}}
        layers = [layer] if self.config.exists() else []
        content = self.config.read_bytes() if layers else b""
        desired = NEW + DISABLE if inherited else NEW
        config = tomllib.loads((desired if overrides else content).decode())
        skills = expected.copy()
        if extra:
            skills.add(("gz-skills:retired", self.home / "plugins/cache/old/SKILL.md"))
        if duplicate and cwd != self.root:
            skills.add(("gzlite:check", self.home / "extra/SKILL.md"))
        return codex_native.Discovery(self.home, config, layers, frozenset(skills))

    def profile(self, *, duplicate=False, inherited=False, prior=False, extra=False):
        bundle = cli.bundle()
        bundle["template_version"] = "0.19.0"
        name = "gzlite-0-19-0"
        snapshot = self.home / ".tmp/marketplaces" / name
        snapshot.mkdir(parents=True)
        for path in (
            ".agents/plugins/marketplace.json",
            ".claude-plugin/marketplace.json",
            "plugins/gzlite/.codex-plugin/plugin.json",
            "plugins/gzlite/.claude-plugin/plugin.json",
        ):
            data = cli._bundle_document(path)
            if "marketplace" in path:
                data["name"] = name
            else:
                data["version"] = "0.19.0"
            (snapshot / path).parent.mkdir(parents=True)
            (snapshot / path).write_text(json.dumps(data))
        (snapshot / "bundle.json").write_text(json.dumps(bundle))
        installed, expected = self._profile_installations(bundle, name, snapshot)

        def inspect(binary, cwd, overrides=()):
            return self._profile_discovery(
                cwd,
                overrides,
                expected,
                duplicate=duplicate,
                inherited=inherited,
                prior=prior,
                extra=extra,
            )

        self.enterContext(mock.patch.object(cli, "require_tagged_release", return_value=bundle))
        self.enterContext(mock.patch.object(codex_native, "_inspect", side_effect=inspect))
        self.enterContext(mock.patch.object(codex_native, "_git_pin"))
        self.enterContext(
            mock.patch.object(
                codex_native, "_run", return_value=json.dumps({"installed": installed})
            )
        )
        self.enterContext(
            mock.patch.object(
                codex_native,
                "_published_skills",
                side_effect=lambda plugin, source, location: {
                    (f"{plugin}:check", location / "skills/check/SKILL.md")
                },
            )
        )
        return snapshot

    def test_preparation_checks_nested_discovery_before_switch(self):
        self.profile(duplicate=True)
        with (
            self.assertRaisesRegex(cli.AdoptionError, "duplicate"),
            codex_candidate.prepared(self.root, NEW),
        ):
            self.fail("duplicate reached switch")
        self.assertEqual(self.config.read_bytes(), OLD)

    def test_tampered_catalog_refuses_switch(self):
        snapshot = self.profile()
        (snapshot / ".agents/plugins/marketplace.json").write_text("{}")
        with (
            self.assertRaisesRegex(cli.AdoptionError, "marketplace"),
            codex_candidate.prepared(self.root, NEW),
        ):
            self.fail("tampered catalog reached switch")
        self.assertEqual(self.config.read_bytes(), OLD)

    def test_bootstrap_requires_explicit_trust_before_any_project_layer_exists(self):
        self.profile()
        self.config.unlink()
        with self.assertRaises(cli.AdoptionError), codex_candidate.prepared(self.root, NEW):
            self.fail("untrusted bootstrap reached switch")
        self.assertFalse(self.config.exists())
        (self.home / "config.toml").write_text(
            f'[projects.{json.dumps(str(self.root))}]\ntrust_level = "trusted"\n'
        )
        with codex_candidate.prepared(self.root, NEW) as verify:
            self.assertFalse(self.config.exists())
            self.config.write_bytes(NEW)
            verify()
        with codex_candidate.prepared(self.root, NEW, verify_only=True) as verify:
            verify()

    def test_refresh_of_new_catalog_preserves_other_user_selection(self):
        snapshot = self.profile(inherited=True)
        staged = snapshot.rename(snapshot.with_name("fixture"))
        with (
            mock.patch.object(
                codex_native.Preparation, "_refresh", side_effect=lambda: staged.rename(snapshot)
            ),
            codex_candidate.prepared(self.root, NEW + DISABLE) as verify,
        ):
            self.assertEqual(self.config.read_bytes(), OLD)
            self.config.write_bytes(NEW + DISABLE)
            verify()

    def test_native_stderr_cannot_disclose_settings(self):
        with (
            mock.patch("subprocess.run", return_value=mock.Mock(returncode=1, stderr="private")),
            self.assertRaises(cli.AdoptionError) as caught,
        ):
            codex_native._run("codex", ["plugin", "list"], self.root)
        self.assertNotIn("private", str(caught.exception))

    def test_nested_settings_block_all_native_probes(self):
        self.profile()
        for directory in (".codex", "src"):
            config = self.root / directory / ".codex/config.toml"
            config.parent.mkdir(parents=True)
            config.write_text('[mcp_servers.example]\ncommand = "private"\n')
            with (
                self.subTest(directory=directory),
                mock.patch.object(
                    codex_native, "_inspect", side_effect=AssertionError("native probe")
                ),
                self.assertRaises(cli.AdoptionError),
                codex_candidate.prepared(self.root, NEW),
            ):
                self.fail("nested settings reached switch")
            config.unlink()
            self.assertEqual(self.config.read_bytes(), OLD)

    def test_linked_nested_configuration_blocks_native_probes(self):
        self.profile()
        directory = self.root / "src"
        directory.mkdir()
        try:
            (directory / ".codex").symlink_to(self.home, target_is_directory=True)
        except OSError as error:
            self.skipTest(str(error))
        with (
            mock.patch.object(codex_native, "_inspect", side_effect=AssertionError("native probe")),
            self.assertRaises(cli.AdoptionError),
            codex_candidate.prepared(self.root, NEW),
        ):
            self.fail("linked settings reached switch")
        self.assertEqual(self.config.read_bytes(), OLD)

    def test_temporary_overrides_cannot_hide_inherited_prior_activation(self):
        self.profile(prior=True)
        with (
            self.assertRaisesRegex(cli.AdoptionError, "inherited"),
            codex_candidate.prepared(self.root, NEW),
        ):
            self.fail("inherited old selection reached switch")
        self.assertEqual(self.config.read_bytes(), OLD)

    def test_other_cache_cannot_contribute_unique_managed_skill(self):
        self.profile(extra=True)
        with (
            self.assertRaisesRegex(cli.AdoptionError, "unexpected"),
            codex_candidate.prepared(self.root, NEW),
        ):
            self.fail("unexpected skill reached switch")
        self.assertEqual(self.config.read_bytes(), OLD)
