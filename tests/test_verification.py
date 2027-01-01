"""Exercise the adopter verifier at its command-line boundary."""

import os
import re
import subprocess
import sys
import tempfile
import unittest
from importlib.metadata import version
from pathlib import Path
from textwrap import dedent

ROOT = Path(__file__).resolve().parents[1]
PYTHON_PIN = (ROOT / ".python-version").read_text(encoding="utf-8").strip()
HOOK = """repos:
  - repo: local
    hooks:
      - id: unittest
        name: unittest and bootstrap verification
        entry: uv run --locked gz-starter verify --project .
        language: system
        pass_filenames: false
        always_run: true
        stages: [pre-commit]
"""
DIRECT_HOOK = HOOK.replace(
    "gz-starter verify --project .", "python -m unittest discover -s tests -v"
).replace("        stages: [pre-commit]\n", "")
FOCUSED_HOOK = HOOK.replace(
    "gz-starter verify --project .", "gzlite verify --project . --focused --"
).replace("pass_filenames: false", "pass_filenames: true\n        require_serial: true")
SETTINGS_DEPENDENCY = f'dependencies = ["pydantic-settings=={version("pydantic-settings")}"]\n'
PROJECT = f"""[project]
name = "sample-totals"
version = "0.1.0"
readme = "README.md"
requires-python = ">=3.14,<3.15"
{SETTINGS_DEPENDENCY.rstrip()}

[tool.uv]
package = false
required-version = ">=0.13.5"
python-preference = "only-managed"
"""
SETTINGS_FILE = '{"schema_version":1,"limit":2}\n'
SETTINGS_LOADER = dedent("""\
    from pathlib import Path

    from pydantic import Field
    from pydantic_settings import BaseSettings

    class FixtureSettings(BaseSettings):
        schema_version: int
        limit: int = Field(ge=1)

    def load_settings(path: Path) -> FixtureSettings:
        return FixtureSettings.model_validate_json(path.read_bytes())
    """)
PARALLEL_PROJECT = (
    PROJECT + '\n[dependency-groups]\ndev = ["gzlite[verification]"]\n'
    f'\n[tool.uv.sources]\ngzlite = {{ path = "{ROOT.as_posix()}", editable = true }}\n'
)
WORKFLOW_PATH = ".github/workflows/verify-python.yml"
DESIGN = ROOT / "docs/superpowers/specs/2026-11-21-bootstrap-verification-design-edition-3.md"
WORKFLOW = (
    DESIGN.read_text(encoding="utf-8")
    .split("```yaml\n")[2]
    .split("```", 1)[0]
    .replace("PYTHON_VERSION: '3.14.10'", f"PYTHON_VERSION: '{PYTHON_PIN}'", 1)
)
POSIX_WORKFLOW = (
    ROOT / "src/gzlite/resources/templates/verification/verify-python-posix.yml"
).read_text(encoding="utf-8")
WINDOWS_WORKFLOW = (
    ROOT / "src/gzlite/resources/templates/verification/verify-python.yml"
).read_text(encoding="utf-8")
FIXTURE_MANIFEST = "tests/fixtures/sample_workspace/pyproject.toml"
ARCHIVED_README = "docs/ARCHIVED-README.md"
WORKSPACE_FIXTURE = dedent(
    """\
    [tool.uv.workspace]
    members = []

    [tool.ty]
    """
)
DECLARED_ARTIFACTS = dedent(
    f"""
    [tool.gzlite.verify]
    fixture_pyprojects = ["{FIXTURE_MANIFEST}"]
    archived_markdown = ["{ARCHIVED_README}"]
    """
)


def run(root: Path, *command: str) -> subprocess.CompletedProcess[str]:
    """Run a real fixture command outside the producer checkout."""
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"UV_PROJECT_ENVIRONMENT", "VIRTUAL_ENV", "PYTHONPATH", "SKIP"}
        and not key.startswith("GIT_")
    }
    return subprocess.run(
        command,
        cwd=root,
        env=env,
        check=False,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )


class VerificationProject(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="gz-verify-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.write("pyproject.toml", PROJECT)
        self.write("README.md", "# Sample totals\n")
        self.write("settings.json", SETTINGS_FILE)
        self.write(".python-version", PYTHON_PIN + "\n")
        self.write(".pre-commit-config.yaml", HOOK)
        # A locked publisher sync can install wheels without populating registry metadata.
        lock = run(self.root, "uv", "lock")
        self.assertEqual(lock.returncode, 0, lock.stderr)

    def write(self, path: str, content: str) -> Path:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        if path == "pyproject.toml" and "settings_check =" not in content:
            declaration = 'settings_check = "fixture_application_settings:load_settings"\n'
            header = re.search(r"^\[tool\.(?:gzlite|gz-starter)\.verify\]\n", content, re.M)
            if header:
                content = content[: header.end()] + declaration + content[header.end() :]
            else:
                content += "\n[tool.gzlite.verify]\n" + declaration
        if target.suffix == ".py":
            loader = self.root / "fixture_application_settings.py"
            if not loader.exists():
                loader.write_text(SETTINGS_LOADER, encoding="utf-8")
        target.write_text(content, encoding="utf-8", newline="\n")
        return target

    def verify(self, *options):
        return run(self.root, sys.executable, "-m", "gzlite", "verify", "--project", ".", *options)

    def lock_parallel_project(self, settings: str = "") -> None:
        self.write("pyproject.toml", PARALLEL_PROJECT + settings)
        # Registry metadata for the extra may be absent from a clean runner's cache.
        lock = run(self.root, "uv", "lock")
        self.assertEqual(lock.returncode, 0, lock.stderr)

    def assert_blocked(self, *messages):
        result = self.verify()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertNotIn("bootstrap PASS", result.stdout)
        for message in messages:
            self.assertIn(message, result.stdout + result.stderr)


class VerificationCliTests(VerificationProject):
    def test_no_settings_blocks_both_adopter_commands(self):
        (self.root / "settings.json").unlink()
        self.assert_blocked("settings.json")
        result = self.verify_settings()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("settings.json", result.stderr)

    def test_no_runtime_settings_preserves_bootstrap_and_product_tests(self):
        manifest = self.root / "pyproject.toml"
        manifest.write_text(
            PROJECT.replace(SETTINGS_DEPENDENCY, "")
            + '\n[tool.gzlite.verify]\nruntime_settings = "none"\n',
            encoding="utf-8",
        )
        (self.root / "settings.json").unlink()
        lock = run(self.root, "uv", "lock")
        self.assertEqual(lock.returncode, 0, lock.stderr)
        self.assert_settings_inapplicable()
        tests = self.root / "tests"
        tests.mkdir()
        product = tests / "test_product.py"
        suite = "import unittest\n\nclass Product(unittest.TestCase):\n    def test_product(self): "
        product.write_text(suite + "self.fail('product failure')\n", encoding="utf-8")
        self.assert_blocked("product failure", "settings not applicable")
        product.write_text(suite + "self.assertEqual(2 + 2, 4)\n", encoding="utf-8")
        self.assert_settings_inapplicable()
        manifest.write_text(PROJECT.replace(SETTINGS_DEPENDENCY, ""), encoding="utf-8")
        self.assert_blocked("settings.json")

    def assert_settings_inapplicable(self):
        for command in (self.verify_settings, self.verify):
            with self.subTest(command=command.__name__):
                result = command()
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("settings not applicable", result.stdout)
                self.assertNotIn("settings PASS", result.stdout)

    def test_runtime_settings_rejects_invalid_values_and_conflicts_in_both_commands(self):
        (self.root / "settings.json").unlink()
        for declaration in (
            '[tool.gz-starter.verify]\nruntime_settings = "none"',
            '[tool.gzlite.verify]\nruntime_settings = "optional"',
            "[tool.gzlite.verify]\nruntime_settings = false",
            '[tool.gzlite.verify]\nruntime_settings = "none"\nsettings_check = "app:load"',
            '[tool.gzlite.verify]\nruntime_settings = "none"\nsettings_file = "settings.json"',
            '[tool.gzlite.verify]\nruntime_settings = "none"\nsettings_package = "pyproject.toml"',
        ):
            (self.root / "pyproject.toml").write_text(
                PROJECT + "\n" + declaration + "\n", encoding="utf-8"
            )
            for command in (self.verify_settings, self.verify):
                with self.subTest(declaration=declaration, command=command.__name__):
                    result = command()
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("runtime_settings", result.stderr)

    def verify_settings(self):
        return run(
            self.root,
            sys.executable,
            "-m",
            "gzlite",
            "runtime-settings",
            "verify",
            "--project",
            ".",
        )

    def test_both_gates_reach_the_project_settings_loader(self):
        self.write(
            "tests/test_implementation.py",
            "import unittest\n\nclass Application(unittest.TestCase):\n"
            "    def test_product(self): self.assertEqual(2 + 2, 4)\n",
        )
        for verify in (self.verify_settings, self.verify):
            result = verify()
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("settings PASS", result.stdout)
        self.write("settings.json", '{"schema_version":1,"limit":0}\n')
        self.assert_blocked("could not import the loader or validate the selected file")
        result = self.verify_settings()
        self.assertEqual(result.returncode, 1)
        self.assertIn("validate the selected file", result.stderr)

    def test_settings_gate_rejects_an_unbound_loader_and_a_transitive_dependency(self):
        loader = self.write(
            "fixture_application_settings.py",
            SETTINGS_LOADER.replace("path.read_bytes()", 'b\'{"schema_version":1,"limit":2}\''),
        )
        self.assertIn("accepted a missing settings.json", self.verify_settings().stderr)
        loader.write_text(SETTINGS_LOADER, encoding="utf-8")
        manifest = self.root / "pyproject.toml"
        before = manifest.read_text(encoding="utf-8")
        manifest.write_text(before.replace(SETTINGS_DEPENDENCY, ""), encoding="utf-8")
        result = self.verify_settings()
        self.assertEqual(result.returncode, 1)
        self.assertIn("declare pydantic-settings", result.stderr)

    def test_settings_gate_requires_a_declared_callable_that_returns_settings(self):
        loader = self.write(
            "fixture_application_settings.py",
            "def load_settings(path): return {'limit': 2}\n",
        )
        self.assertIn("did not return a Pydantic BaseSettings", self.verify_settings().stderr)
        loader.write_text(
            "from pydantic_settings import BaseSettings\n\n"
            "def load_settings(path):\n    path.read_bytes()\n    return BaseSettings()\n",
            encoding="utf-8",
        )
        self.assertIn(
            "model must be defined in the configuring checkout", self.verify_settings().stderr
        )
        manifest = self.root / "pyproject.toml"
        before = manifest.read_text(encoding="utf-8")
        manifest.write_text(
            before.replace('settings_check = "fixture_application_settings:load_settings"\n', ""),
            encoding="utf-8",
        )
        result = self.verify_settings()
        self.assertEqual(result.returncode, 1)
        self.assertIn("declare the project's module:callable loader", result.stderr)
        self.assertTrue(loader.is_file())

    def test_settings_gate_uses_the_declared_workspace_member(self):
        owner = "packages/fixture"
        self.write(
            "pyproject.toml",
            PROJECT.replace(SETTINGS_DEPENDENCY, "")
            + f'\n[tool.uv.workspace]\nmembers = ["{owner}"]\n'
            + '\n[tool.gzlite.verify]\nsettings_check = "fixture_settings:load_settings"\n'
            + f'settings_package = "{owner}/pyproject.toml"\n'
            + f'settings_file = "{owner}/settings.json"\n',
        )
        (self.root / "settings.json").unlink()
        self.write(f"{owner}/settings.json", SETTINGS_FILE)
        manifest = self.root / owner / "pyproject.toml"
        manifest.write_text(
            '[project]\nname = "fixture-settings"\nversion = "0.1.0"\n'
            'requires-python = ">=3.14,<3.15"\n'
            + SETTINGS_DEPENDENCY
            + '[build-system]\nrequires = ["uv_build"]\nbuild-backend = "uv_build"\n',
            encoding="utf-8",
        )
        self.write(f"{owner}/src/fixture_settings/__init__.py", SETTINGS_LOADER)
        lock = run(self.root, "uv", "lock")
        self.assertEqual(lock.returncode, 0, lock.stdout + lock.stderr)
        result = self.verify_settings()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("settings PASS; application loader reached", result.stdout)

    def test_gzlite_hook_and_workflow_pass(self):
        self.write(".pre-commit-config.yaml", HOOK.replace("gz-starter verify", "gzlite verify"))
        self.write(WORKFLOW_PATH, WORKFLOW.replace("gz-starter verify", "gzlite verify"))
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_split_workflows_pair_with_focused_hook_and_run_full_once(self):
        for recipe in (WINDOWS_WORKFLOW, POSIX_WORKFLOW):
            with self.subTest(recipe=recipe.splitlines()[0]):
                self.assertEqual(recipe.count("uv run --locked gzlite verify --project .\n"), 2)
                self.assertEqual(recipe.count("SKIP: unittest\n"), 2)
                self.write(WORKFLOW_PATH, recipe)
                self.write(".pre-commit-config.yaml", HOOK)
                self.assert_blocked("migrate the unittest hook and workflow together")
                self.write(".pre-commit-config.yaml", FOCUSED_HOOK)
                result = self.verify()
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.write(WORKFLOW_PATH, recipe.replace("SKIP: unittest", "SKIP: ty", 1))
                self.assert_blocked("workflow differs")

    def test_standalone_verifier_accounts_for_a_direct_unittest_hook(self):
        hook = self.write(".pre-commit-config.yaml", DIRECT_HOOK)
        test = self.write(
            "tests/test_totals.py",
            "import unittest\n\nclass TotalsTest(unittest.TestCase):\n"
            "    def test_sum(self):\n        self.assertEqual(sum([2, 3]), 5)\n",
        )
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Ran 1 test", result.stdout + result.stderr)

        test.write_text(
            test.read_text(encoding="utf-8").replace("), 5)", "), 6)"), encoding="utf-8"
        )
        self.assert_blocked("FAIL: test_sum")
        self.assertEqual(hook.read_text(encoding="utf-8"), DIRECT_HOOK)

    def test_successful_substitute_cannot_replace_unittest(self):
        self.write(
            "tests/test_totals.py",
            "import unittest\n\nclass TotalsTest(unittest.TestCase):\n"
            "    def test_sum(self):\n        self.assertEqual(2 + 3, 5)\n",
        )
        substitute = DIRECT_HOOK.replace(
            "python -m unittest discover -s tests -v", "python -c pass"
        )
        self.assertNotEqual(substitute, DIRECT_HOOK)
        self.write(".pre-commit-config.yaml", substitute)
        self.assert_blocked(".pre-commit-config.yaml")
        self.write(".pre-commit-config.yaml", DIRECT_HOOK)
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Ran 1 test", result.stdout + result.stderr)

    def test_direct_hook_cannot_substitute_for_bootstrap_or_canonical_ci(self):
        self.write(".pre-commit-config.yaml", DIRECT_HOOK)
        self.assert_blocked(".pre-commit-config.yaml")
        self.write("src/totals.py", "total = 5\n")
        self.assert_blocked("missing unittest start directory tests")
        self.write(WORKFLOW_PATH, WORKFLOW)
        self.assert_blocked(".pre-commit-config.yaml")

    def test_direct_hook_rejects_changed_discovery_or_ineligible_configuration(self):
        self.write("src/totals.py", "total = 5\n")
        for hook in (
            DIRECT_HOOK.replace("-s tests", "-s alternate"),
            DIRECT_HOOK.replace("always_run: true", "always_run: false"),
            DIRECT_HOOK + "default_stages: [manual]\n",
        ):
            with self.subTest(hook=hook):
                self.write(".pre-commit-config.yaml", hook)
                self.assert_blocked(".pre-commit-config.yaml")
        self.write(".pre-commit-config.yaml", DIRECT_HOOK)
        self.write(
            "pyproject.toml", PROJECT + '\n[tool.gzlite.verify]\npattern = "test_unit*.py"\n'
        )
        self.assert_blocked(".pre-commit-config.yaml")

    def test_separately_owned_unittest_suite_is_run_and_accounted_for(self):
        self.write(".pre-commit-config.yaml", DIRECT_HOOK)
        source = (
            "import unittest\n\nclass TotalsTest(unittest.TestCase):\n"
            "    def test_sum(self):\n        self.assertEqual(sum([2, 3]), 5)\n"
        )
        self.write("tests/test_totals.py", source)
        self.write("tools/checks/test_report.py", source)
        self.assert_blocked("did not collect owned cases from: tools/checks/test_report.py")

        settings = self.write(
            "pyproject.toml",
            PROJECT + "\n[dependency-groups]\nhygiene = []\n"
            "\n[[tool.gzlite.verify.additional_suites]]\n"
            'start = "tools/checks"\npattern = "test_*.py"\ngroups = ["hygiene"]\n',
        )
        lock = run(self.root, "uv", "lock", "--offline")
        self.assertEqual(lock.returncode, 0, lock.stderr)
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stderr.count("Ran 1 test"), 2)
        self.assertIn("unittest suite: tools/checks", result.stdout)

        self.write("tools/checks/test_report.py", source.replace("), 5)", "), 6)"))
        self.assert_blocked("unittest suite: tools/checks", "FAIL: test_sum")
        self.write("tools/checks/test_report.py", source)
        self.write("tools/other/test_unowned.py", source)
        self.assert_blocked("did not collect owned cases from: tools/other/test_unowned.py")
        (self.root / "tools/other/test_unowned.py").unlink()

        text = settings.read_text(encoding="utf-8")
        for valid, invalid in (
            ('start = "tools/checks"', 'start = "tests/nested"'),
            ('start = "tools/checks"', 'start = "../outside"'),
            ('groups = ["hygiene"]', 'groups = ["missing"]'),
        ):
            with self.subTest(invalid=invalid):
                self.write("pyproject.toml", text.replace(valid, invalid))
                self.assert_blocked("additional_suites")

    def test_posix_workflow_keeps_bootstrap_and_runs_product_tests(self):
        self.lock_parallel_project()
        self.write(".pre-commit-config.yaml", FOCUSED_HOOK)
        self.write(WORKFLOW_PATH, POSIX_WORKFLOW)
        bootstrap = self.verify()
        self.assertEqual(bootstrap.returncode, 0, bootstrap.stdout + bootstrap.stderr)
        self.assertIn("not applicable: pre-implementation", bootstrap.stdout)
        self.write(
            "tests/test_totals.py",
            "import unittest\n\nclass TotalsTest(unittest.TestCase):\n"
            "    def test_sum(self):\n        self.assertEqual(sum([2, 3]), 5)\n",
        )
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Ran 1 test", result.stdout + result.stderr)

    def test_posix_workflow_rejects_runner_and_gate_changes(self):
        for original, replacement in (
            ("ubuntu-24.04", "ubuntu-latest"),
            ("  linux:", "  windows:"),
            ('= "$GITHUB_SHA"', '= "$(git rev-parse HEAD)"'),
            ("UV_SHA256: '", "UV_SHA256: 'invalid-"),
            ("    runs-on: ubuntu-24.04", "    if: false\n    runs-on: ubuntu-24.04"),
            ("          uv run --locked gzlite verify --project .\n", ""),
        ):
            with self.subTest(original=original, replacement=replacement):
                self.assertIn(original, POSIX_WORKFLOW)
                self.write(WORKFLOW_PATH, POSIX_WORKFLOW.replace(original, replacement))
                self.assert_blocked(WORKFLOW_PATH)

    def test_canonical_bootstrap_validates_state_and_legacy_cannot_pass(self):
        self.write(".gzlite/bundle.lock.json", "{}")
        state = self.write(".gzlite/settings.toml", "invalid TOML")
        self.assert_blocked(".gzlite/settings.toml")
        state.write_text("enabled = true\n", encoding="utf-8")
        self.write(".skills-first/other.md", "# Unrelated\n")
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stderr)
        for directory in (".skills-first", ".gz-starter"):
            legacy = self.write(f"{directory}/settings.toml", "enabled = true\n")
            self.assert_blocked(f"{directory}/settings.toml", "run gzlite migrate")
            self.assertEqual(legacy.read_bytes(), b"enabled = true\n")
            legacy.unlink()
        state.unlink()
        (self.root / ".gzlite/bundle.lock.json").unlink()
        self.write(".skills-first/settings.toml", "enabled = true\n")
        self.assert_blocked(".skills-first/settings.toml", "run gzlite migrate")

    def test_locked_docs_config_and_supported_workflow_pass(self):
        for trigger_key in ("on:", "'on':"):
            with self.subTest(trigger_key=trigger_key):
                self.write(WORKFLOW_PATH, WORKFLOW.replace("on:\n", trigger_key + "\n", 1))
                result = self.verify()
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("not applicable: pre-implementation", result.stdout)
                self.assertIn("README.md", result.stdout)
                self.assertIn(WORKFLOW_PATH, result.stdout)

    def test_broken_artifact_fails_before_bootstrap_and_lock_is_preserved(self):
        initial_lock = (self.root / "uv.lock").read_bytes()
        for path, contents in (
            ("pyproject.toml", "[project\n"),
            ("pyproject.toml", PROJECT.replace("0.1.0", "0.2.0")),
            (".codex/config.toml", "unset ="),
            (".gz-skills/settings.json", "{"),
            ("README.md", "[Details](missing.md)"),
            (WORKFLOW_PATH, "jobs: ["),
        ):
            with self.subTest(path=path, contents=contents):
                target = self.root / path
                previous = target.read_bytes() if target.exists() else None
                self.write(path, contents)
                self.assert_blocked("uv.lock" if "0.2.0" in contents else path)
                self.assertEqual((self.root / "uv.lock").read_bytes(), initial_lock)
                if previous is None:
                    target.unlink()
                else:
                    target.write_bytes(previous)
        (self.root / "uv.lock").unlink()
        self.assert_blocked("uv.lock")
        self.assertFalse((self.root / "uv.lock").exists())

    def test_missing_readme_and_broken_local_anchor_fail(self):
        (self.root / "README.md").unlink()
        self.assert_blocked("README.md")
        self.write("README.md", "[Missing](#missing)\n")
        self.assert_blocked("#missing")

    def test_balanced_parentheses_in_a_local_markdown_link_are_supported(self):
        self.write("README.md", "[Notes](docs/note(sample).md#overview)\n")
        self.write("docs/note(sample).md", "# Overview\n")
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_disabled_or_ambiguous_hook_cannot_pass_direct_verification(self):
        for change in (
            "repos: []\n",
            HOOK + HOOK[HOOK.index("      - id:") :],
            HOOK.replace("[pre-commit]", "[manual]"),
            HOOK + "        files: '^src/'\n",
            HOOK.replace("always_run: true", "always_run: 1"),
            HOOK + "exclude: '^docs/'\n",
            HOOK + "repos: []\n",
        ):
            with self.subTest(change=change):
                self.write(".pre-commit-config.yaml", change)
                self.assert_blocked(".pre-commit-config.yaml")
        (self.root / ".pre-commit-config.yaml").unlink()
        self.assert_blocked(".pre-commit-config.yaml")

    def test_routine_hook_with_existing_flags_preserves_bootstrap(self):
        self.write(
            ".pre-commit-config.yaml",
            HOOK + "      - id: ruff-check\n        name: Ruff check\n"
            "        entry: uv run --locked ruff check --quiet\n        language: system\n",
        )
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_changed_workflow_shape_and_unsafe_yaml_fail(self):
        for change in (
            WORKFLOW.replace("shell: pwsh", "shell: cmd"),
            WORKFLOW.replace("uv sync --locked", "uv sync", 1),
            WORKFLOW.replace("push:\n", "push:\n    paths: ['src/**']\n", 1),
            WORKFLOW.replace("shell: pwsh", "shell: pwsh\n        name: invalid", 1),
            WORKFLOW.replace("runs-on: macos-15", "runs-on: macos-15\n    if: false"),
            WORKFLOW.replace("      - name: Run project gate", "      - continue-on-error: true"),
            WORKFLOW + "jobs: {}\n",
            WORKFLOW + "---\njobs: {}\n",
            WORKFLOW + "extra: !special x\n",
            "base: &base {name: value}\ncopy: {<<: *base}\n",
        ):
            with self.subTest(change=change[-30:]):
                self.write(WORKFLOW_PATH, change)
                self.assert_blocked(WORKFLOW_PATH)

    def test_artifacts_require_tests_even_when_ignored_untracked_or_outside_src(self):
        self.write(".gitignore", "scraps/\n")
        for path, contents in (
            ("scraps/totals.py", "total = 42\n"),
            ("bin/reconcile", "#!/bin/sh\nexit 0\n"),
            ("maintenance/tools.ps1", "Write-Output 'example'\n"),
            (".github/workflows/extra.yml", "jobs: {other: {steps: [{run: echo sample}]}}\n"),
            (".github/actions/local/action.yml", "runs: {using: composite, steps: []}\n"),
        ):
            with self.subTest(path=path):
                target = self.write(path, contents)
                self.assert_blocked(path, "test")
                target.unlink()

    def test_extensionless_git_executable_mode_requires_tests(self):
        self.write("fixture_application_settings.py", SETTINGS_LOADER)
        target = self.write("run-summary", "example command\n")
        for args in (("init",), ("add", "--chmod=+x", target.name)):
            result = run(self.root, "git", *args)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_blocked(target.name, "test")

    def test_workspace_is_rejected_without_rewriting_its_hook(self):
        self.write("pyproject.toml", PROJECT + "\n[tool.uv.workspace]\nmembers = []\n")
        self.assert_blocked("workspace")
        self.assertEqual((self.root / ".pre-commit-config.yaml").read_bytes(), HOOK.encode())

    def test_standalone_tool_config_does_not_hide_the_owning_project_settings(self):
        self.write("legacy/.ruff.toml", "line-length = 90\n")
        self.assert_blocked("legacy/.ruff.toml", "pyproject.toml")

    def test_declared_fixture_and_archive_pass_with_owned_tests(self):
        self.write("pyproject.toml", PROJECT + DECLARED_ARTIFACTS + 'start = "tests"')
        self.write(FIXTURE_MANIFEST, WORKSPACE_FIXTURE)
        archive = dedent(
            """\
            # Archived guidance

            [Contents](#archived-guidance)
            [Upstream](docs/policy.md)
            """
        )
        self.write(ARCHIVED_README, archive)
        self.write("README.md", f"[Archive]({ARCHIVED_README}#archived-guidance)")
        self.write(
            "tests/test_workspace_fixture.py",
            dedent(
                f"""\
                import shutil
                import subprocess
                import tempfile
                import tomllib
                import unittest
                from pathlib import Path

                class WorkspaceFixtureTest(unittest.TestCase):
                    def test_workspace_settings(self):
                        source = Path({FIXTURE_MANIFEST!r})
                        with tempfile.TemporaryDirectory() as target:
                            manifest = Path(target) / source.name
                            shutil.copyfile(source, manifest)
                            config = tomllib.loads(manifest.read_text(encoding='utf-8'))
                            self.assertIn('workspace', config['tool']['uv'])
                            self.assertIn('ty', config['tool'])
                            subprocess.run(['uv', 'lock', '--offline', '--project', target],
                                           check=True)
                """
            ),
        )
        result = self.verify()
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0, output)
        self.assertIn(f"fixture manifest: {FIXTURE_MANIFEST}", output)
        self.assertIn(f"archived Markdown: {ARCHIVED_README}", output)
        self.assertIn("Ran 1 test", output)
        self.assertEqual((self.root / FIXTURE_MANIFEST).read_bytes(), WORKSPACE_FIXTURE.encode())
        self.assertEqual((self.root / ARCHIVED_README).read_bytes(), archive.encode())

        nested_test = self.write(
            "tests/fixtures/sample_workspace/test_totals.py",
            dedent(
                """\
                import tomllib
                import unittest
                from pathlib import Path

                class FixtureManifestTest(unittest.TestCase):
                    def test_workspace_metadata(self):
                        manifest = Path(__file__).with_name('pyproject.toml')
                        config = tomllib.loads(manifest.read_text(encoding='utf-8'))
                        self.assertIn('workspace', config['tool']['uv'])
                """
            ),
        )
        self.assert_blocked(nested_test.name, "did not collect owned cases")

    def test_declared_artifacts_keep_other_config_and_link_checks(self):
        legacy = DECLARED_ARTIFACTS.replace("tool.gzlite.verify", "tool.gz-starter.verify")
        self.write("pyproject.toml", PROJECT + legacy)
        self.write(
            FIXTURE_MANIFEST,
            dedent(
                """\
                [project]
                name = "sample-project"

                [tool.ty]
                """
            ),
        )
        self.write(ARCHIVED_README, "[Upstream](../docs/policy.md)")
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        nested = self.write("tests/fixtures/other/pyproject.toml", "[tool.ty]")
        self.assert_blocked("tests/fixtures/other/pyproject.toml", "owning root")
        nested.unlink()
        broken = self.write("docs/active.md", "[Missing](missing.md)")
        self.assert_blocked("active.md", "broken local link")
        self.write("docs/active.md", f"[Missing]({Path(ARCHIVED_README).name}#missing)")
        self.assert_blocked("active.md", "missing Markdown anchor")
        broken.unlink()
        self.write(ARCHIVED_README, "[Missing](#missing)")
        self.assert_blocked("ARCHIVED-README.md", "missing Markdown anchor")

    def test_declared_artifacts_reject_invalid_file_selections(self):
        self.write(FIXTURE_MANIFEST, WORKSPACE_FIXTURE)
        self.write(ARCHIVED_README, "# Archived guidance")
        for value in (
            '"tests/fixtures/sample_workspace/pyproject.toml"',
            "[false]",
            '["pyproject.toml"]',
            '["tests/fixtures/*/pyproject.toml"]',
            '["tests/fixtures/missing/pyproject.toml"]',
            '["tests/fixtures/sample_workspace/../sample_workspace/pyproject.toml"]',
            f'["{FIXTURE_MANIFEST}", "{FIXTURE_MANIFEST}"]',
        ):
            with self.subTest(value=value):
                declaration = dedent(
                    f"""
                    [tool.gzlite.verify]
                    fixture_pyprojects = {value}
                    """
                )
                self.write("pyproject.toml", PROJECT + declaration)
                self.assert_blocked("fixture_pyprojects")
        (self.root / FIXTURE_MANIFEST).unlink()
        declaration = dedent(
            f"""
            [tool.gzlite.verify]
            archived_markdown = ["{ARCHIVED_README}"]
            """
        )
        package = PROJECT.replace('readme = "README.md"', f'readme = "{ARCHIVED_README}"')
        self.write("pyproject.toml", package + declaration)
        self.assert_blocked("archived_markdown", "package README")

    def test_declared_fixture_requires_valid_toml_and_an_independent_project(self):
        self.write("pyproject.toml", PROJECT + DECLARED_ARTIFACTS)
        self.write(ARCHIVED_README, "# Archived guidance")
        for manifest, error in (
            ("[tool.ty", "invalid TOML"),
            ("[tool.ty]", "must define a named [project] or [tool.uv.workspace]"),
        ):
            with self.subTest(manifest=manifest):
                self.write(FIXTURE_MANIFEST, manifest)
                self.assert_blocked(FIXTURE_MANIFEST, error)

    def test_sensitive_file_is_inventory_only(self):
        self.write(".env", "#!/bin/sh\nDO_NOT_DISPLAY_EXAMPLE_SECRET\n")
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("DO_NOT_DISPLAY_EXAMPLE_SECRET", result.stdout + result.stderr)

    def test_opaque_reference_is_not_a_verification_input_but_authored_paths_are(self):
        self.write("docs/reference material.pdf", "not opened by the verifier")
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("reference material.pdf", result.stdout)
        self.write("tools/invalid name.py", "print('must not execute')\n")
        self.assert_blocked("tools/invalid name.py", "spaces are unsupported")

    def test_regular_file_skill_aliases_are_limited_to_exact_targets(self):
        self.write("plugins/gzlite/skills/gzl-update/SKILL.md", "# Update\n")
        for alias in (".agents", ".claude"):
            self.write(f"{alias}/skills/gzl-update", "../../plugins/gzlite/skills/gzl-update")
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.write(".agents/skills/gzl-update", "../../other")
        self.assert_blocked(".agents/skills/gzl-update")

    def test_installed_update_skill_directory_is_an_ordinary_adopter_asset(self):
        self.write(".agents/skills/gzl-update/SKILL.md", "# Update\n")
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("gzl-update/SKILL.md", result.stdout)

    def test_native_opencode_jsonc_preserves_valid_comments_and_trailing_commas(self):
        path = self.write("opencode.jsonc", '{\n  // local settings\n  "plugin": [],\n}\n')
        before = path.read_bytes()
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(path.read_bytes(), before)

    def test_inventory_classifies_deeply_nested_source(self):
        source = self.write("a/" * 40 + "report.py", "count = 1\n").relative_to(self.root)
        probe = dedent("""
            import sys
            from pathlib import Path
            from gzlite.verification_inventory import inventory_project

            # Leave room for one traversal frame per directory and path handling.
            sys.setrecursionlimit(65)
            inventory = inventory_project(Path.cwd())
            source = Path(sys.argv[1])
            assert source in inventory.paths and source in inventory.triggers
            """)
        result = run(self.root, sys.executable, "-c", probe, source.as_posix())
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_symlinked_source_and_excluded_directory_fail(self):
        try:
            (self.root / "linked.py").symlink_to(self.root / "README.md")
        except OSError as error:
            self.skipTest(f"symlinks unavailable: {error.__class__.__name__}")
        self.assert_blocked("linked.py")
        (self.root / "linked.py").unlink()
        (self.root / ".venv").symlink_to(self.root, target_is_directory=True)
        self.assert_blocked(".venv")

    def test_superpowers_tool_state_is_not_project_input(self):
        try:
            checkout = self.write(".superpowers/sdd/run/checkout/README.md", "# Nested\n")
            checkout.parent.joinpath(".agents/skills").mkdir(parents=True)
            checkout.parent.joinpath(".agents/skills/link").symlink_to(checkout)
        except OSError as error:
            self.skipTest(f"symlinks unavailable: {error.__class__.__name__}")
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        import shutil

        shutil.rmtree(self.root / ".superpowers")
        (self.root / ".superpowers").symlink_to(self.root, target_is_directory=True)
        self.assert_blocked(".superpowers")

    @unittest.skipIf(os.name == "nt", "requires POSIX file modes")
    def test_unreadable_path_fails(self):
        path = self.write("unreadable.txt", "example")
        path.chmod(0)
        self.addCleanup(path.chmod, 0o600)
        self.assert_blocked("unreadable.txt")

    @unittest.skipUnless(os.name == "nt", "requires Windows junctions")
    def test_windows_junction_is_rejected_before_traversal(self):
        target = self.root / "elsewhere"
        target.mkdir()
        sentinel = target / "sentinel.txt"
        sentinel.write_bytes(b"external content")
        for name in ("linked", ".skills-first", ".gz-starter"):
            with self.subTest(name=name):
                junction = self.root / name
                result = run(
                    self.root, "cmd", "/d", "/c", "mklink", "/J", str(junction), str(target)
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                try:
                    self.assert_blocked(name)
                    self.assertEqual(sentinel.read_bytes(), b"external content")
                finally:
                    junction.rmdir()

    @unittest.skipIf(os.name == "nt", "Windows junction coverage runs separately")
    def test_state_links_are_rejected_before_verification_reads_files(self):
        state = self.root / ".skills-first"
        state.mkdir()
        external = self.write("elsewhere/sentinel.txt", "external content")
        marker = state / "settings.toml"
        marker.symlink_to(external)
        self.assert_blocked("starter state symlink", ".skills-first/settings.toml")
        self.assertEqual(external.read_bytes(), b"external content")


if __name__ == "__main__":
    unittest.main()
