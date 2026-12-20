"""Verify built artifacts and installed CLI behavior outside the checkout."""

import hashlib
import json
import os
import secrets
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import zipfile
from collections.abc import Callable
from email.parser import BytesParser
from pathlib import Path
from textwrap import dedent
from typing import Any

from gzlite.cli import ORIGIN, marketplace
from gzlite.gitenv import clean_git_env

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_DIRECTORY = "gzlite/resources/templates/verification"
WORKFLOW = f"{WORKFLOW_DIRECTORY}/verify-python.yml"
POSIX_WORKFLOW = f"{WORKFLOW_DIRECTORY}/verify-python-posix.yml"
UPDATE_SKILL = "plugins/gzlite/skills/gzl-update/SKILL.md"
PLUGIN_FILES = (
    UPDATE_SKILL,
    "plugins/gzlite/skills/gzl-update/agents/openai.yaml",
    "plugins/gzlite/.claude-plugin/plugin.json",
    "plugins/gzlite/.codex-plugin/plugin.json",
)


def run(
    *command: str, cwd: Path, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    """Run a verification command and retain decoded failure diagnostics."""
    return subprocess.run(
        command,
        cwd=cwd,
        env=env,
        text=True,
        encoding="utf-8",
        errors="strict",
        capture_output=True,
        check=True,
    )


def verify_archives(wheel: Path, sdist: Path) -> None:
    """Allow only the owned update skill and verify every packaged resource."""
    with zipfile.ZipFile(wheel) as archive:
        names = archive.namelist()
        for recipe in (WORKFLOW, POSIX_WORKFLOW):
            if recipe not in names or archive.read(recipe) != (ROOT / "src" / recipe).read_bytes():
                raise ValueError(f"Wheel is missing or differs from the adopter recipe: {recipe}")
        verify_extra_metadata(archive)
        allowed = f"gzlite/resources/{UPDATE_SKILL}"
        if {name for name in names if name.endswith("/SKILL.md")} != {allowed}:
            raise ValueError("Wheel must contain exactly the template-owned update skill")
        if any(name.startswith(("tests/", "tools/")) for name in names):
            raise ValueError("Unexpected development files or skills in wheel")
        if "gzlite/resources/docs/engineering/architectural-decisions.md" not in names:
            raise ValueError("Wheel is missing the canonical ADR policy")
        for relative in (
            "bundle.json",
            "settings.json",
            ".agents/plugins/marketplace.json",
            ".claude-plugin/marketplace.json",
            "templates/AGENTS-gzlite.MD",
            *PLUGIN_FILES,
            "docs/engineering/architectural-decisions.md",
        ):
            content = archive.read(f"gzlite/resources/{relative}")
            if content != (ROOT / relative).read_bytes():
                raise ValueError(f"Wheel resource differs from authority: {relative}")
    _verify_sdist_contents(sdist)


def _verify_sdist_contents(sdist: Path) -> None:
    with tarfile.open(sdist) as archive:
        names = archive.getnames()
        top = names[0].split("/", 1)[0]
        if f"{top}/settings.json" not in names:
            raise ValueError("Source distribution is missing the publisher settings file")
        if not any(name.endswith("/tests/test_starter.py") for name in names):
            raise ValueError("Source distribution is missing adoption tests")
        roadmap = f"{top}/templates/ROADMAP.md"
        roadmap_source = archive.extractfile(roadmap) if roadmap in names else None
        if roadmap_source is None:
            raise ValueError("Source distribution is missing the roadmap template")
        with roadmap_source as content:
            if content.read() != (ROOT / "templates/ROADMAP.md").read_bytes():
                raise ValueError("Source distribution roadmap template differs from authority")
        for relative in (
            "examples/application_foundations/pyproject.toml",
            "examples/application_foundations/README.md",
            "examples/application_foundations/settings.json",
            "examples/application_foundations/src/example_foundations/configuration.py",
            ".github/dependabot.yml",
            "opencode.json",
            "baselines/xplane/pyproject.toml",
            "baselines/xplane/uv.lock",
            "baselines/xplane/.python-version",
            "baselines/xplane/README.md",
            "tools/engineering/cognitive_qualification.py",
            "tools/engineering/cognitive_check.py",
            "tools/engineering/fixtures/cognitive-v1.json",
            *PLUGIN_FILES,
        ):
            if not any(name.endswith(f"/{relative}") for name in names):
                raise ValueError(f"Source distribution is missing baseline input: {relative}")
        if any("/.venv/" in name for name in names):
            raise ValueError("Source distribution contains a development environment")


def verify_extra_metadata(archive: zipfile.ZipFile) -> None:
    """Compare installed base dependencies and the optional verifier boundary."""
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    entry = next(name for name in archive.namelist() if name.endswith(".dist-info/METADATA"))
    metadata = BytesParser().parsebytes(archive.read(entry))
    dependencies = metadata.get_all("Requires-Dist", [])
    if metadata.get_all("Provides-Extra", []) != ["verification"]:
        raise ValueError("Wheel has the wrong dependency/extra boundary")
    expected = {(requirement, "") for requirement in project["dependencies"]}
    expected.update(
        (requirement, 'extra == "verification"')
        for requirement in project["optional-dependencies"]["verification"]
    )
    parsed = set()
    for line in dependencies:
        requirement, _, marker = line.lower().replace("'", '"').partition(";")
        parsed.add((requirement.strip(), marker.strip()))
    if parsed != expected:
        raise ValueError("Wheel dependencies differ from project metadata")


def install_from_lock(
    wheel: Path, python: Path, directory: Path, env: dict[str, str] | None = None
) -> None:
    """Exercise wheel dependency resolution while constraining it to the publisher lock."""
    locked = run(
        "uv", "export", "--locked", "--no-dev", "--no-emit-project", "--no-hashes", cwd=ROOT
    ).stdout
    constraints = directory / "locked-dependencies.txt"
    constraints.write_text(locked, encoding="utf-8")
    # A cold cache can lack index metadata even after syncing the publisher lock.
    try:
        run(
            "uv",
            "pip",
            "install",
            "--constraint",
            str(constraints),
            "--python",
            str(python),
            str(wheel),
            cwd=directory,
            env=env,
        )
    except subprocess.CalledProcessError as error:
        raise ValueError(
            f"Locked install failed for {wheel.name}\n{error.stderr.strip()}"
        ) from None


def release_fixture(directory: Path, version: str) -> tuple[str, str, dict[str, str]]:
    """Serve an invented release through Git's normal origin lookup."""
    origin = directory / "fixture-origin"
    origin.mkdir()
    config = directory / "git-config" / "git" / "config"
    config.parent.mkdir(parents=True)
    env = {**clean_git_env(), "XDG_CONFIG_HOME": str(config.parent.parent)}

    def git(*args: str) -> str:
        return run(
            "git",
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.invalid",
            *args,
            cwd=origin,
            env=env,
        ).stdout.strip()

    git("init", "--quiet", "--initial-branch=main")
    bundle = (ROOT / "bundle.json").read_bytes()
    if json.loads(bundle)["template_version"] != version:
        raise ValueError("Fixture release version differs from the running bundle")
    (origin / "bundle.json").write_bytes(bundle)
    git("add", "bundle.json")
    git("commit", "--quiet", "--message=Fixture release")
    pin = git("rev-parse", "HEAD")
    git("tag", "--annotate", f"v{version}", "--message=Fixture release")
    git("commit", "--quiet", "--allow-empty", "--message=Unpublished fixture")
    untagged = git("rev-parse", "HEAD")
    git("config", "--file", str(config), "--add", f"url.{origin.as_uri()}.insteadOf", ORIGIN)
    return pin, untagged, env


def verify_native_hosts(command: Path, directory: Path, pin: str, env: dict[str, str]) -> None:
    """Exercise new host configuration and repair from the installed artifact."""
    for host, config in (
        ("claude", ".claude/settings.json"),
        ("opencode", "opencode.json"),
    ):
        target = directory / host
        target.mkdir()
        args = (
            str(command),
            "configure",
            "--project",
            str(target),
            "--host",
            host,
            "--starter-ref",
            pin,
        )
        run(*args, "--apply", cwd=directory, env=env)
        if not (target / config).is_file():
            raise ValueError(f"Installed helper omitted {host} configuration")
        if list(target.rglob("SKILL.md")):
            raise ValueError(f"Installed helper copied a skill for {host}")
        if host == "claude":
            settings = json.loads((target / config).read_bytes())
            if settings["enabledPlugins"].get(f"gzlite@{marketplace()}") is not True:
                raise ValueError("Installed helper omitted the Claude gzlite activation")
        if json.loads(run(*args, "--apply", cwd=directory, env=env).stdout)["writes"]:
            raise ValueError(f"Installed {host} configuration is not idempotent")
        lock = (target / ".gzlite/bundle.lock.json").read_bytes()
        run(
            str(command),
            "localize",
            "--project",
            str(target),
            "--host",
            host,
            "--starter-ref",
            pin,
            "--apply",
            cwd=directory,
            env=env,
        )
        if (target / ".gzlite/bundle.lock.json").read_bytes() != lock:
            raise ValueError(f"Installed {host} scope repair changed adoption provenance")


def verify_policy_modes(command: Path, directory: Path, pin: str, env: dict[str, str]) -> None:
    """Verify both policy access forms from an installed wheel without a checkout."""
    source = (ROOT / "docs/engineering/architectural-decisions.md").read_bytes()
    for host in ("codex", "claude", "opencode"):
        for mode in ("link", "local"):
            _verify_policy_mode(command, directory, pin, env, source, host, mode)


def _verify_policy_mode(
    command: Path,
    directory: Path,
    pin: str,
    env: dict[str, str],
    source: bytes,
    host: str,
    mode: str,
) -> None:
    target = directory / f"policy-{host}-{mode}"
    target.mkdir()
    args = (
        str(command),
        "configure",
        "--project",
        str(target),
        "--starter-ref",
        pin,
        "--host",
        host,
    )
    run(*args, "--adr-policy", mode, cwd=directory, env=env)
    if list(target.iterdir()):
        raise ValueError("Installed policy preview wrote files")
    run(*args, "--adr-policy", mode, "--apply", cwd=directory, env=env)
    local = target / ".gzlite/architectural-decisions.md"
    if mode == "local" and local.read_bytes() != source:
        raise ValueError("Installed local policy differs from the canonical bytes")
    if mode == "link" and local.exists():
        raise ValueError("Installed link mode created a policy copy")
    lock = json.loads((target / ".gzlite/bundle.lock.json").read_bytes())
    if lock["adr_policy"]["source_sha256"] != hashlib.sha256(source).hexdigest():
        raise ValueError("Installed policy provenance hash differs")
    if json.loads(run(*args, "--apply", cwd=directory, env=env).stdout)["writes"]:
        raise ValueError("Installed helper did not preserve policy selection")
    status = json.loads(
        run(str(command), "status", "--project", str(target), cwd=directory, env=env).stdout
    )
    if status["adr_policy"]["mode"] != mode or status["runtime_readiness"] != "unverified":
        raise ValueError("Installed policy status changed selection or claimed readiness")


def verify_state_directory(command: Path, directory: Path, pin: str, env: dict[str, str]) -> None:
    """Exercise legacy-state refusal and the canonical state folder with the installed helper."""
    target = directory / "relocation"
    target.mkdir()
    configure = (str(command), "configure", "--project", str(target), "--starter-ref", pin)
    status = (str(command), "status", "--project", str(target))
    current = target / ".gzlite"

    def refused(args: tuple[str, ...]) -> None:
        result = subprocess.run(
            args, cwd=directory, env=env, capture_output=True, text=True, check=False
        )
        if result.returncode != 2 or "run gzlite migrate" not in result.stderr:
            raise ValueError(f"Installed state check did not request migration: {result.stderr}")

    for name in (".gz-starter", ".skills-first"):
        legacy = target / name
        legacy.mkdir()
        marker = legacy / "bundle.lock.json"
        marker.write_bytes(b"legacy marker")
        refused((*configure, "--apply"))
        refused(status)
        if current.exists() or marker.read_bytes() != b"legacy marker":
            raise ValueError("Installed helper changed state during a refused legacy command")
        marker.unlink()
        legacy.rmdir()
    run(*configure, "--adr-policy", "local", "--apply", cwd=directory, env=env)
    if not (current / "bundle.lock.json").is_file():
        raise ValueError("Installed helper did not write the canonical state folder")
    if json.loads(run(*status, cwd=directory, env=env).stdout)["status"] != "configured":
        raise ValueError("Installed helper did not recognize a configured target")
    if json.loads(run(*configure, "--apply", cwd=directory, env=env).stdout)["writes"]:
        raise ValueError("Installed helper changed a configured target")


def verify_release_commands(
    command: Path, directory: Path, target: Path, pin: str, env: dict[str, str]
) -> None:
    """Run the bridge and maintenance commands through the installed wheel."""
    program = str(command)
    profile = json.loads(
        run(
            program, "project-settings", "inspect", "--project", str(target), cwd=directory, env=env
        ).stdout
    )
    if profile.get("profile") is not None:
        raise ValueError("Installed project-settings inferred an adopter profile")

    catalog = directory / "fixture-catalog"
    skill = catalog / "skills/gzs-fixture"
    (skill / "agents").mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        "---\nname: gzs-fixture\ndescription: Invented skill.\n---\n\n"
        "## Discovery and fallback\n\nRead the project instructions.\n",
        encoding="utf-8",
    )
    (skill / "agents/openai.yaml").write_text(
        "policy:\n  allow_implicit_invocation: true\n", encoding="utf-8"
    )
    report = run(program, "catalog", "check", "--root", str(catalog), cwd=directory, env=env)
    if json.loads(report.stdout) != []:
        raise ValueError("Installed catalog check reported findings on the clean fixture")
    report = run(
        program,
        "portability",
        "--check",
        "subprocess-errors",
        "--root",
        str(catalog),
        cwd=directory,
        env=env,
    )
    if json.loads(report.stdout) != []:
        raise ValueError("Installed portability check reported findings on the clean fixture")

    legacy = directory / "fixture-legacy"
    old_state = legacy / ".gz-starter/bundle.lock.json"
    old_state.parent.mkdir(parents=True)
    old_state.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "starter": {
                    "repository": "https://github.com/tvproductions/gz-starter.git",
                    "version": "0.13.0",
                    "revision": "98acc5aeec3f3b6ad61171a647dbc0ab7a44b7c6",
                },
                "host": "codex",
                "components": json.loads((ROOT / "bundle.json").read_bytes())["components"],
            }
        ),
        encoding="utf-8",
    )
    legacy_fragment = legacy / "AGENTS.skills-first.md"
    local_fragment = b"# Prior instructions\r\n\r\nKeep this local amendment.\r\n"
    legacy_fragment.write_bytes(local_fragment)
    before = old_state.read_bytes()
    ref = ("--starter-ref", pin)
    migration = json.loads(
        run(
            program,
            "migrate",
            "--project",
            str(legacy),
            *ref,
            cwd=directory,
            env=env,
        ).stdout
    )
    if migration["status"] != "preview" or not migration["fingerprint"]:
        raise ValueError("Installed migrate did not preview a reviewable adoption plan")
    if old_state.read_bytes() != before or (legacy / ".gzlite").exists():
        raise ValueError("Installed migrate preview wrote adopter state")

    applied = json.loads(
        run(
            program,
            "migrate",
            "--project",
            str(legacy),
            *ref,
            "--apply",
            "--fingerprint",
            migration["fingerprint"],
            cwd=directory,
            env=env,
        ).stdout
    )
    if applied["status"] != "migrated" or old_state.exists() or legacy_fragment.exists():
        raise ValueError("Installed helper did not apply the reviewed legacy migration")
    if (legacy / ".gzlite/migrated" / legacy_fragment.name).read_bytes() != local_fragment:
        raise ValueError("Installed migrate did not preserve the edited fragment")
    assert_installed_fragment(legacy)

    refresh = json.loads(
        run(
            program,
            "freshen",
            "--project",
            str(legacy),
            *ref,
            cwd=directory,
            env=env,
        ).stdout
    )
    if refresh["status"] != "current" or refresh["writes"] or refresh["deletes"]:
        raise ValueError("Installed freshen did not recognize a current adopter")


def assert_installed_fragment(project: Path) -> None:
    """Check the exact new path and the active link through the built package."""
    fragment = project / "AGENTS-gzlite.MD"
    if not fragment.is_file():
        raise ValueError("Installed helper did not write AGENTS-gzlite.MD")
    if "## Roadmap, release scope and changelog" not in fragment.read_text(encoding="utf-8"):
        raise ValueError("Installed adopter instructions omit the roadmap guidance")
    if "(AGENTS-gzlite.MD)" not in (project / "AGENTS.md").read_text(encoding="utf-8"):
        raise ValueError("Installed helper did not link the new adopter guidance")


def verify_existing_gzlite_adopter(
    command: Path, directory: Path, pin: str, env: dict[str, str], lock: dict[str, Any]
) -> None:
    """Freshen an invented 0.14.1 adopter and verify pointer and backup handling."""
    from gzlite.history import load_history

    old = next(release for release in load_history().releases if release.version == "0.14.1")
    project = directory / "existing-gzlite"
    state = project / ".gzlite"
    state.mkdir(parents=True)
    lock["starter"] = {"repository": ORIGIN, "version": old.version, "revision": old.revision}
    (state / "bundle.lock.json").write_text(json.dumps(lock), encoding="utf-8")
    legacy_fragment = project / "AGENTS.skills-first.md"
    edited = b"# Modified fragment\n\nLocal guidance.\n"
    legacy_fragment.write_bytes(edited)
    skill = project / ".agents/skills/gzl-update/SKILL.md"
    skill.parent.mkdir(parents=True)
    if old.update_skill_template is None:
        raise ValueError("The historical fixture is missing its update skill template")
    skill.write_text(old.update_skill_template, encoding="utf-8")
    authored = "\n## Project rules\n\nKeep this rule.\n"
    (project / "AGENTS.md").write_text(old.agents_md_template + authored, encoding="utf-8")
    args = (str(command), "freshen", "--project", str(project), "--starter-ref", pin)
    preview = json.loads(run(*args, cwd=directory, env=env).stdout)
    if not legacy_fragment.exists() or (project / "AGENTS-gzlite.MD").exists():
        raise ValueError("Installed freshen preview wrote project files")
    if not skill.is_file() or not any(
        item["path"] == skill.relative_to(project).as_posix() for item in preview["deletes"]
    ):
        raise ValueError("Installed freshen did not preview retirement of the existing skill")
    applied = json.loads(
        run(
            *args, "--apply", "--fingerprint", preview["fingerprint"], cwd=directory, env=env
        ).stdout
    )
    if applied["status"] != "freshened" or legacy_fragment.exists():
        raise ValueError("Installed freshen did not retire the previous fragment")
    if skill.parent.exists() or any(
        item["path"].endswith("/SKILL.md") for item in applied["replaced"]
    ):
        raise ValueError("Installed freshen did not retire the unedited skill copy cleanly")
    assert_installed_fragment(project)
    if not (project / "AGENTS.md").read_text(encoding="utf-8").endswith(authored):
        raise ValueError("Installed freshen changed project-owned instructions")
    saved = state / f"migrated/freshen-{old.revision[:12]}" / legacy_fragment.name
    if saved.read_bytes() != edited:
        raise ValueError("Installed freshen did not preserve the local fragment")
    repeat = json.loads(run(*args, cwd=directory, env=env).stdout)
    if repeat["status"] != "current" or repeat["writes"] or repeat["deletes"]:
        raise ValueError("Installed freshen repeated an already completed change")


def verify_fixture(sdist: Path) -> None:
    """Build the reference from delivered source and verify clean installed use."""
    with tempfile.TemporaryDirectory(prefix="starter-foundations-") as temporary:
        directory = Path(temporary)
        source = directory / "source"
        source.mkdir()
        with tarfile.open(sdist) as archive:
            top = archive.getnames()[0].split("/")[0]
            archive.extractall(source, filter="data")
        fixture = source / top / "examples/application_foundations"
        artifacts = directory / "artifacts"
        sentinel = secrets.token_hex(24)
        protected = directory / "protected-parent-output.txt"
        protected.write_text("parent environment must not change this", encoding="utf-8")
        parent_environment = dict(os.environ) | {
            "EXAMPLE_FOUNDATIONS_CONFIG": str(directory / "missing-parent-config.json"),
            "EXAMPLE_FOUNDATIONS_MESSAGE": "parent override must not load",
            "EXAMPLE_FOUNDATIONS_OUTPUT_FILE": str(protected),
        }
        clean = {
            key: value
            for key, value in parent_environment.items()
            if key not in ("PYTHONPATH", "PYTHONHOME")
            and not key.startswith("EXAMPLE_FOUNDATIONS_")
        }
        clean["EXAMPLE_FOUNDATIONS_TOKEN"] = sentinel
        run(
            "uv",
            "build",
            "--no-sources",
            "--project",
            str(fixture),
            "--out-dir",
            str(artifacts),
            cwd=directory,
            env=clean,
        )
        project = tomllib.loads((fixture / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        version = project["version"]
        wheel = artifacts / f"example_foundations-{version}-py3-none-any.whl"
        _verify_fixture_archive(wheel, sentinel)
        environment = directory / "env"
        run("uv", "venv", "--python", sys.executable, str(environment), cwd=directory, env=clean)
        scripts = environment / ("Scripts" if os.name == "nt" else "bin")
        python = scripts / ("python.exe" if os.name == "nt" else "python")
        command = scripts / (
            "example-foundations.exe" if os.name == "nt" else "example-foundations"
        )
        install_from_lock(wheel, python, directory, clean)
        outside = directory / "outside"
        outside.mkdir()
        config_root = directory / "operator"
        config_root.mkdir()
        settings = config_root / "settings.json"
        settings.write_text(
            '{"schema_version":1,"message":"external settings survive"}', encoding="utf-8"
        )
        before = settings.read_bytes()
        arguments = (
            str(python),
            "-I",
            "-m",
            "example_foundations",
            "--config-root",
            str(config_root),
        )
        result = run(*arguments, cwd=outside, env=clean)
        if protected.read_text(encoding="utf-8") != "parent environment must not change this":
            raise ValueError("Installed fixture followed an inherited output override")
        if json.loads(result.stdout) != {"text": "external settings survive"}:
            raise ValueError("Installed reference did not load external settings")
        if run(str(command), "--version", cwd=outside, env=clean).stdout.strip() != version:
            raise ValueError("Installed fixture entry point has the wrong version")
        run(
            str(python),
            "-I",
            "-c",
            "from example_foundations import load_settings, Settings, Overrides",
            cwd=outside,
            env=clean,
        )
        consumer = outside / "consumer.py"
        consumer.write_text(
            'from example_foundations import Settings\ncount: int = Settings("hello", 1, (), None).repeat\n',
            encoding="utf-8",
        )
        run(
            "uv",
            "run",
            "--locked",
            "ty",
            "check",
            "--python",
            str(python),
            str(consumer),
            cwd=ROOT,
            env=clean,
        )
        consumer.write_text(
            'from example_foundations import Settings\ncount: str = Settings("hello", 1, (), None).repeat\n',
            encoding="utf-8",
        )
        rejected = subprocess.run(
            ["uv", "run", "--locked", "ty", "check", "--python", str(python), str(consumer)],
            cwd=ROOT,
            env=clean,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        if (
            rejected.returncode != 1
            or "invalid-assignment" not in rejected.stdout + rejected.stderr
        ):
            raise ValueError("Installed reference types did not reject an invalid consumer")
        run(
            "uv",
            "pip",
            "install",
            "--offline",
            "--no-deps",
            "--reinstall",
            "--python",
            str(python),
            str(wheel),
            cwd=outside,
            env=clean,
        )
        if settings.read_bytes() != before:
            raise ValueError("Code replacement changed operator settings")
        run(*arguments, cwd=outside, env=clean)
        missing = subprocess.run(
            [*arguments, "--config", str(config_root / "missing.json")],
            cwd=outside,
            env=clean,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        if missing.returncode != 2 or missing.stdout:
            raise ValueError("Invalid explicit settings did not fail before output")
        settings.write_text(
            '{"schema_version":1,"credential_ref":"env:EXAMPLE_FOUNDATIONS_TOKEN"}',
            encoding="utf-8",
        )
        clean["EXAMPLE_FOUNDATIONS_TOKEN"] = sentinel
        diagnostics = run(*arguments, "--check-config", cwd=outside, env=clean)
        if clean["EXAMPLE_FOUNDATIONS_TOKEN"] in diagnostics.stdout + diagnostics.stderr:
            raise ValueError("Installed reference leaked an injected credential")


def _verify_fixture_archive(wheel: Path, sentinel: str) -> None:
    with zipfile.ZipFile(wheel) as archive:
        if "example_foundations/py.typed" not in archive.namelist():
            raise ValueError("Reference library is missing its typing marker")
        if any(sentinel.encode() in archive.read(name) for name in archive.namelist()):
            raise ValueError("Fixture distribution leaked a test credential")


def write_verification_fixture(project: Path, wheel: Path) -> dict[Path, bytes]:
    """Seed an invented existing adopter using the actual packaged workflow."""
    project.mkdir()
    sources = {
        "README.md": "# Sample totals\n\n[Handoff](docs/handoff.md).\n",
        "docs/handoff.md": "# Handoff\n\nRuntime design awaits project approval.\n",
        "docs/upstream.md": "[Original policy](docs/upstream-policy.md)",
        "fixtures/sample_project/pyproject.toml": dedent(
            """\
            [project]
            name = "sample-project"
            version = "0.0.0"

            [tool.ty]
            """
        ),
        ".gitignore": ".venv/\n__pycache__/\n",
        ".python-version": (ROOT / ".python-version").read_text(encoding="utf-8"),
        "settings.json": '{"schema_version":1,"limit":8}\n',
        "pyproject.toml": (
            '[project]\nname = "sample-totals"\nversion = "0.1.0"\nreadme = "README.md"\n'
            'requires-python = ">=3.14,<3.15"\ndependencies = ["pydantic-settings"]\n\n'
            '[tool.uv]\npackage = false\nrequired-version = ">=0.13.5"\n'
            'python-preference = "only-managed"\n\n'
            '[tool.gzlite.verify]\ntop_level = "."\nsettings_check = "totals:load_settings"\n'
            + dedent(
                """\
                fixture_pyprojects = ["fixtures/sample_project/pyproject.toml"]
                archived_markdown = ["docs/upstream.md"]
                """
            )
        ),
        ".pre-commit-config.yaml": (
            "repos:\n  - repo: local\n    hooks:\n"
            "      - id: unittest\n        name: unittest and bootstrap verification\n"
            "        entry: uv run --locked gzlite verify --project . --focused --\n"
            "        language: system\n        pass_filenames: true\n        require_serial: true\n"
            "        always_run: true\n        stages: [pre-commit]\n"
        ),
    }
    with zipfile.ZipFile(wheel) as archive:
        sources[".github/workflows/verify-python.yml"] = archive.read(WORKFLOW).decode("utf-8")
    paths = {}
    for name, content in sources.items():
        path = project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        paths[path] = path.read_bytes()
    return paths


def assert_verification_fault(
    project: Path, command: tuple[str, ...], expected: str, env: dict[str, str]
) -> None:
    """Require a nonzero result that reached the intended verification fault."""
    result = subprocess.run(
        command,
        cwd=project,
        env=env,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    output = result.stdout + result.stderr
    if result.returncode != 1 or expected not in output or "bootstrap PASS" in output:
        raise ValueError(
            f"Expected verification failure {expected!r}, got {result.returncode}: {output}"
        )


def verify_installed_verification(
    wheel: Path, base_command: Path, directory: Path, pin: str, release_env: dict[str, str]
) -> None:
    """Exercise base and extra installs through the adopter command and hook."""
    env = {
        key: value
        for key, value in release_env.items()
        if key not in {"PYTHONPATH", "PYTHONHOME", "UV_PROJECT_ENVIRONMENT", "VIRTUAL_ENV", "SKIP"}
        and not key.startswith("GIT_")
    }
    project = directory / "verification-adopter"
    preserved = write_verification_fixture(project, wheel)
    assert_verification_fault(
        project,
        (str(base_command), "verify", "--project", "."),
        "install gzlite[verification]",
        env,
    )
    run(
        "uv",
        "add",
        "--dev",
        f"gzlite[verification] @ {wheel.as_uri()}",
        "pre-commit==4.7.0",
        "coverage==7.18.0",
        cwd=project,
        env=env,
    )
    for name in ("pyproject.toml", "uv.lock"):
        path = project / name
        preserved[path] = path.read_bytes()
    prefix = ("uv", "run", "--locked")
    configure = (*prefix, "gzlite", "configure", "--project", ".", "--starter-ref", pin)
    run(*configure, cwd=project, env=env)
    if any(path.read_bytes() != expected for path, expected in preserved.items()):
        raise ValueError("Installed preview changed adopter files")
    run(*configure, "--apply", cwd=project, env=env)
    provenance = project / ".gzlite/bundle.lock.json"
    preserved[provenance] = provenance.read_bytes()
    repeated = run(*configure, "--apply", cwd=project, env=env)
    if json.loads(repeated.stdout)["writes"]:
        raise ValueError("Installed adoption failed the existing-adopter no-op check")
    if any(path.read_bytes() != expected for path, expected in preserved.items()):
        raise ValueError("Installed configure changed existing adopter files or provenance")
    run("git", "init", cwd=project, env=env)
    run("git", "add", ".", cwd=project, env=env)
    run("uv", "sync", "--locked", cwd=project, env=env)
    workflow = project / ".github/workflows/verify-python.yml"
    with zipfile.ZipFile(wheel) as archive:
        posix = archive.read(POSIX_WORKFLOW)
    check = (*prefix, "gzlite", "verify", "--project", ".")
    workflow.write_bytes(posix)
    if "not applicable: pre-implementation" not in run(*check, cwd=project, env=env).stdout:
        raise ValueError("Installed verifier did not accept the POSIX bootstrap recipe")
    workflow.write_bytes(posix.replace(b"ubuntu-24.04", b"ubuntu-latest"))
    assert_verification_fault(project, check, "workflow differs", env)
    workflow.write_bytes(preserved[workflow])
    verify_installed_hook(project, env)
    if any(path.read_bytes() != expected for path, expected in preserved.items()):
        raise ValueError("Installed verification changed existing adopter files")


def verify_installed_hook(project: Path, env: dict[str, str]) -> None:
    """Exercise the unchanged adopter hook and preserve an existing coverage failure."""
    prefix = ("uv", "run", "--locked")
    check = (*prefix, "gzlite", "verify", "--project", ".")
    gate = (*prefix, "pre-commit", "run", "--all-files")
    bootstrap = run(*gate, "--verbose", cwd=project, env=env)
    if "not applicable: pre-implementation" not in bootstrap.stdout:
        raise ValueError("Installed verifier did not report the real bootstrap status")
    settings = project / "settings.json"
    original_settings = settings.read_bytes()
    settings.unlink()
    assert_verification_fault(project, gate, "settings.json", env)
    settings.write_bytes(original_settings)
    (project / "totals.py").write_text(
        "from pydantic_settings import BaseSettings\n\n"
        "class TotalsSettings(BaseSettings):\n    schema_version: int\n    limit: int\n\n"
        "def load_settings(path):\n    return TotalsSettings.model_validate_json(path.read_bytes())\n\n"
        "def combine(a, b):\n    if a > 0:\n        return a + b\n    return b\n",
        encoding="utf-8",
    )
    assert_verification_fault(project, gate, "missing unittest start directory", env)
    tests = project / "tests"
    tests.mkdir()
    (tests / "__init__.py").touch()
    test = tests / "test_totals.py"
    template = (
        "import unittest\nfrom totals import combine\n"
        "class TotalsTests(unittest.TestCase):\n"
        "    def test_combines_values(self):\n"
        "        self.assertEqual(combine(2, 3), {expected}, 'reached installed test')\n"
    )
    test.write_text(template.format(expected=6), encoding="utf-8")
    assert_verification_fault(project, gate, "reached installed test", env)
    test.write_text(template.format(expected=5), encoding="utf-8")
    verified = run(*check, cwd=project, env=env).stdout
    if "behavior PASS" not in verified or "settings PASS" not in verified:
        raise ValueError("Installed verifier did not confirm adopter-owned behavior")
    standalone = (*prefix, "gzl", "runtime-settings", "verify", "--project", ".")
    if "settings PASS" not in run(*standalone, cwd=project, env=env).stdout:
        raise ValueError(
            "Installed standalone settings verifier did not reach the application loader"
        )
    settings.write_text('{"schema_version":1,"limit":"invalid"}', encoding="utf-8")
    assert_verification_fault(project, check, "validate the selected file", env)
    settings.write_bytes(original_settings)
    hidden = tests / "unimportable"
    hidden.mkdir()
    missed = hidden / "test_missed.py"
    missed.write_text(template.format(expected=6), encoding="utf-8")
    assert_verification_fault(project, gate, "test_missed.py", env)
    missed.unlink()
    hidden.rmdir()
    skipped = template.format(expected=5).replace(
        "    def test_combines_values",
        "    @unittest.skip('fixture skip')\n    def test_combines_values",
    )
    test.write_text(skipped, encoding="utf-8")
    assert_verification_fault(project, gate, "no successful adopter test", env)
    test.write_text(template.format(expected=5), encoding="utf-8")
    assert_existing_coverage_failure(project, env)


def assert_existing_coverage_failure(project: Path, env: dict[str, str]) -> None:
    prefix = ("uv", "run", "--locked", "coverage")
    run(
        *prefix,
        "run",
        "--source=totals",
        "--branch",
        "-m",
        "unittest",
        "discover",
        "-s",
        "tests",
        "-t",
        ".",
        cwd=project,
        env=env,
    )
    report = subprocess.run(
        [*prefix, "report", "--fail-under=100"],
        cwd=project,
        env=env,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if report.returncode != 2 or "Coverage failure" not in report.stdout:
        raise ValueError("Installed adopter coverage gate lost its failing outcome")


def _review_tree(root: Path) -> dict[Path, tuple[int, bytes | None]]:
    """Compare the complete fixture tree outside Git's private storage."""
    return {
        item.relative_to(root): (
            item.lstat().st_mode,
            item.read_bytes() if item.is_file() else None,
        )
        for item in root.rglob("*")
        if item.relative_to(root).parts[0] != ".git"
    }


def check_reviewed_updates(
    command: Path, python: Path, directory: Path, pin: str, env: dict[str, str]
) -> None:
    """Exercise the installed CLI with a historical adopter and a tagged fixture."""
    env = {k: v for k, v in env.items() if k not in {"PYTHONPATH", "PYTHONHOME"}}
    for name, options in (
        ("freshen", ("--candidate", "--review")),
        ("rollback", ("--update", "--pending")),
    ):
        help_text = run(str(command), name, "--help", cwd=directory, env=env).stdout
        if not all(option in help_text for option in options):
            raise ValueError(f"Installed {name} lacks reviewed update options")
    project = directory / "reviewed"
    run("git", "init", "-q", str(project), cwd=directory, env=env)
    run(
        str(python),
        "-I",
        "-c",
        dedent("""
            import sys
            from pathlib import Path
            from gzlite.history import load_history
            sys.path.insert(0, sys.argv[1])
            from fixtures_adopters import render_adopter
            base = next(item for item in load_history().releases if item.tag == "v0.26.0")
            render_adopter(Path(sys.argv[2]), base, "claude")
        """),
        str(ROOT / "tests"),
        str(project),
        cwd=directory,
        env=env,
    )
    fragment = "AGENTS-gzlite.MD"
    (project / fragment).write_bytes(b"Local fixture guidance.\n")
    (project / "ROADMAP.md").write_bytes(b"# Upcoming imports\n")
    (project / "CHANGELOG.md").write_bytes(b"# Released imports\n")
    before = _review_tree(project)
    freshen = ("freshen", "--project", str(project), "--starter-ref", pin)
    candidate = directory / "candidate"

    def invoke(*args: str, refused: bool = False) -> dict[str, Any]:
        result = subprocess.run([str(command), *args], cwd=directory, env=env, capture_output=True)
        if result.returncode != (2 if refused else 0):
            phases = {"--apply": "apply", "--candidate": "export", "--review": "review"}
            phase = next((label for flag, label in phases.items() if flag in args), "preview")
            raise ValueError(f"Unexpected installed {args[0]} {phase} exit {result.returncode}")
        return {} if refused else json.loads(result.stdout)

    if os.name != "posix":
        invoke(*freshen, "--candidate", str(candidate), refused=True)
        if candidate.exists() or before != _review_tree(project):
            raise ValueError("Installed export wrote without private storage")
        return
    _verify_reviewed_round_trip(project, candidate, freshen, before, fragment, invoke)


def _verify_reviewed_round_trip(
    project: Path,
    candidate: Path,
    freshen: tuple[str, ...],
    before: dict[Path, tuple[int, bytes | None]],
    fragment: str,
    invoke: Callable[..., dict[str, Any]],
) -> None:
    other = candidate.with_name("repeat")
    for folder in (candidate, other):
        if not invoke(*freshen, "--candidate", str(folder))["conflicts"]:
            raise ValueError("Installed export missed conflicting instructions")
    if _review_tree(candidate) != _review_tree(other):
        raise ValueError("Installed exports disagree")
    review = (*freshen, "--review", str(candidate))
    if invoke(*review)["fingerprint"] is not None:
        raise ValueError("Installed review approved unresolved conflicts")
    invoke(*review, "--apply", "--fingerprint", "0" * 64, refused=True)
    if before != _review_tree(project):
        raise ValueError("Installed unresolved review changed adopter files")
    resolved = (candidate / "target" / fragment).read_bytes() + b"\nLocal fixture guidance.\n"
    (candidate / "proposed" / fragment).write_bytes(resolved)
    digest = invoke(*review)["fingerprint"]
    applied = invoke(*review, "--apply", "--fingerprint", digest)
    if (project / fragment).read_bytes() != resolved or not applied["retained_fragment"]:
        raise ValueError("Installed apply lost reviewed guidance")
    after = _review_tree(project)
    for record in (Path("ROADMAP.md"), Path("CHANGELOG.md")):
        if after.get(record) != before[record]:
            raise ValueError(f"Installed apply changed project-owned records: {record}")
    undo = ("rollback", "--project", str(project), "--update", applied["update_id"])
    invoke(*undo, "--apply", "--fingerprint", invoke(*undo)["fingerprint"])
    if before != _review_tree(project):
        raise ValueError("Installed undo did not restore the adopter exactly")
    ordinary = invoke(*freshen)
    if (
        ordinary["status"] != "preview"
        or not ordinary["fingerprint"]
        or before != _review_tree(project)
    ):
        raise ValueError("Ordinary installed freshen preview changed after rollback")


def _verify_installed_entry_points(
    python: Path, command: Path, directory: Path, version: str
) -> None:
    scripts = command.parent
    records_env = clean_git_env()
    for key in ("PYTHONPATH", "PYTHONHOME"):
        records_env.pop(key, None)
    for pattern in ("test_records*.py", "test_codex_operations.py"):
        run(
            str(python),
            "-I",
            "-m",
            "unittest",
            "discover",
            "-s",
            str(ROOT / "tests"),
            "-p",
            pattern,
            "-v",
            cwd=directory,
            env=records_env,
        )
    for alias in ("gzl", "gz-starter", "skills-first-starter"):
        bridge = scripts / (f"{alias}.exe" if os.name == "nt" else alias)
        if (
            run(str(bridge), "version", cwd=directory).stdout
            != run(str(command), "version", cwd=directory).stdout
        ):
            raise ValueError(f"Bridge alias {alias} differs from the canonical command")
    result = run(str(python), "-I", "-m", "gzlite", "version", cwd=directory)
    if json.loads(result.stdout)["template_version"] != version:
        raise ValueError("Installed version differs from project metadata")
    gzl = scripts / ("gzl.exe" if os.name == "nt" else "gzl")
    for action in ("schema", "check"):
        if (
            run(str(gzl), "runtime-settings", action, cwd=directory).stdout
            != run(str(command), "runtime-settings", action, cwd=directory).stdout
        ):
            raise ValueError(f"Installed CLI names disagree on runtime settings {action}")


def main() -> None:
    """Inspect archives and exercise the installed helper outside the checkout."""
    metadata = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = metadata["project"]["version"]
    distribution = metadata["project"]["name"].replace("-", "_")
    wheel = ROOT / "dist" / f"{distribution}-{version}-py3-none-any.whl"
    sdist = ROOT / "dist" / f"{distribution}-{version}.tar.gz"
    verify_archives(wheel, sdist)
    verify_fixture(sdist)
    with tempfile.TemporaryDirectory(prefix="starter-wheel-") as temporary:
        directory = Path(temporary)
        environment = directory / "env"
        run("uv", "venv", "--python", sys.executable, str(environment), cwd=directory)
        scripts = environment / ("Scripts" if os.name == "nt" else "bin")
        python = scripts / ("python.exe" if os.name == "nt" else "python")
        command = scripts / ("gzlite.exe" if os.name == "nt" else "gzlite")
        install_from_lock(wheel, python, directory)
        run(str(command), "validate", cwd=directory)
        _verify_installed_entry_points(python, command, directory, version)
        pin, untagged, release_env = release_fixture(directory, version)
        check_reviewed_updates(command, python, directory, pin, release_env)
        target = directory / "adopter"
        target.mkdir()
        unpublished = subprocess.run(
            [
                str(command),
                "configure",
                "--project",
                str(target),
                "--starter-ref",
                untagged,
                "--apply",
            ],
            cwd=directory,
            env=release_env,
            capture_output=True,
            text=True,
            check=False,
        )
        if (
            unpublished.returncode != 2
            or untagged not in unpublished.stderr
            or list(target.iterdir())
        ):
            raise ValueError("Installed helper accepted or wrote files for an unpublished pin")
        args = (str(command), "configure", "--project", str(target), "--starter-ref", pin)
        run(*args, cwd=directory, env=release_env)
        if list(target.iterdir()):
            raise ValueError("Installed preview wrote project files")
        run(*args, "--apply", cwd=directory, env=release_env)
        assert_installed_fragment(target)
        verify_existing_gzlite_adopter(
            command,
            directory,
            pin,
            release_env,
            json.loads((target / ".gzlite/bundle.lock.json").read_bytes()),
        )
        if list(target.rglob("SKILL.md")):
            raise ValueError("Installed helper copied a skill for Codex")
        config = tomllib.loads((target / ".codex/config.toml").read_text(encoding="utf-8"))
        if config["plugins"].get(f"gzlite@{marketplace()}") != {"enabled": True}:
            raise ValueError("Installed helper omitted the Codex gzlite activation")
        repeated = json.loads(run(*args, "--apply", cwd=directory, env=release_env).stdout)
        if repeated["writes"]:
            raise ValueError("Installed repeated adoption was not a no-op")
        status = json.loads(
            run(
                str(command), "status", "--project", str(target), cwd=directory, env=release_env
            ).stdout
        )
        if status["runtime_readiness"] != "unverified":
            raise ValueError("Installed helper falsely claimed runtime readiness")
        verify_native_hosts(command, directory, pin, release_env)
        verify_policy_modes(command, directory, pin, release_env)
        verify_state_directory(command, directory, pin, release_env)
        verify_release_commands(command, directory, target, pin, release_env)
        refused = subprocess.run(
            [str(command), "configure", "--project", str(target)],
            cwd=directory,
            text=True,
            encoding="utf-8",
            errors="strict",
            capture_output=True,
            check=False,
        )
        if refused.returncode != 2:
            raise ValueError("Installed helper inferred provenance outside a starter checkout")
        verify_installed_verification(wheel, command, directory, pin, release_env)
    print("Wheel resources, sdist contents and isolated installed CLI checks passed.")


if __name__ == "__main__":
    main()
