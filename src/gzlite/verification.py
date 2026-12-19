"""Validate an adopter's bootstrap artifacts and enforce test applicability."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from gzlite.paths import space_free, validate_state_directory
from gzlite.verification_artifacts import (
    declared_artifact_paths,
    declared_readme,
    entry_points,
    project_table,
    read_toml,
    validate_config_files,
    validate_markdown,
    validate_tool_configuration,
)
from gzlite.verification_inventory import inventory_project
from gzlite.verification_unittest import (
    DiscoverySelection,
    additional_suites,
    discovery_selection,
    run_adopter_tests,
)
from gzlite.verification_yaml import (
    HOOK_PATH,
    WORKFLOW_PATH,
    additional_workflow_runs,
    hook_has_inline_tooling,
    hook_is_focused,
    read_yaml,
    validate_hook,
    validate_workflow,
)

_REQUIRED = {Path(name) for name in ("pyproject.toml", "uv.lock", ".python-version", HOOK_PATH)}


def _project_root(project: Path) -> Path:
    root = space_free(project).resolve(strict=True)
    if not root.is_dir() or project.is_symlink():
        raise ValueError("project must be an existing directory without a linked root")
    if (root / ".gzkit").exists() or (root / ".gzkit").is_symlink():
        raise ValueError("gzkit projects keep their existing verification")
    return root


def _python_pin(root: Path) -> str:
    pin_file = root / ".python-version"
    pin = pin_file.read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"3\.14\.(?:0|[1-9][0-9]*)", pin):
        raise ValueError(".python-version: expected an exact CPython 3.14 patch")
    actual = ".".join(map(str, sys.version_info[:3]))
    if sys.implementation.name != "cpython" or pin != actual:
        raise ValueError(
            f".python-version: expected CPython {pin}; current interpreter is {actual}"
        )
    return pin


def _workflows(root: Path, paths: set[Path], pin: str, floor: str) -> tuple[set[Path], bool | None]:
    triggers = set()
    focused = None
    for path in sorted(paths):
        relative = path.as_posix()
        if relative == WORKFLOW_PATH:
            focused = validate_workflow((root / path).read_bytes(), pin, floor)
        elif relative.startswith(".github/workflows/") and path.suffix in {".yml", ".yaml"}:
            if additional_workflow_runs((root / path).read_bytes(), relative):
                triggers.add(path)
        elif relative.startswith(".github/actions/") and path.name in {"action.yml", "action.yaml"}:
            read_yaml((root / path).read_bytes(), relative)
            triggers.add(path)
    return triggers, focused


def _check_lock(root: Path) -> None:
    read_toml(root, Path("uv.lock"))
    check = subprocess.run(
        ["uv", "lock", "--check", "--project", str(root), "--managed-python"],
        cwd=root,
        capture_output=True,
        check=False,
    )
    if check.returncode:
        raise ValueError(f"uv.lock: uv lock --check failed (exit {check.returncode})")


def _validate_project_documents(
    root: Path, paths: set[Path], readme: Path | None, archived_markdown: set[Path]
) -> None:
    """Check config and links after confirming the archive declarations."""
    for path in sorted(archived_markdown):
        if path == readme:
            raise ValueError(f"archived_markdown: {path.as_posix()} is the package README")
        if path.suffix.casefold() != ".md":
            raise ValueError(f"archived_markdown: {path.as_posix()} must be a Markdown file")
    validate_config_files(root, paths)
    validate_markdown(root, paths, archived_markdown)


def _verify_hook_mode(
    root: Path,
    triggers: set[Path],
    selection: DiscoverySelection,
    workflow: bool | None,
    *,
    local_focus: bool,
) -> bool:
    hook = validate_hook(
        (root / HOOK_PATH).read_bytes(),
        allow_direct_unittest=bool(triggers)
        and workflow is None
        and selection == DiscoverySelection(),
    )
    focused = hook_is_focused(hook)
    if workflow is not None and workflow != focused:
        raise ValueError(f"{WORKFLOW_PATH}: migrate the unittest hook and workflow together")
    if local_focus and not focused:
        raise ValueError(f"{HOOK_PATH}: focused verification requires the focused hook")
    if hook_has_inline_tooling(hook):
        triggers.add(Path(HOOK_PATH))
    return focused


def verify_project(project: Path, *, changed: tuple[Path, ...] | None = None) -> int:
    """Expose one fail-closed verification entry point for the adopter."""
    try:
        root = _project_root(project)
        validate_state_directory(root)
        inventory = inventory_project(root)
        paths = set(inventory.paths)
        missing = _REQUIRED - paths
        if missing:
            raise ValueError(
                "missing required artifacts: "
                + ", ".join(path.as_posix() for path in sorted(missing))
            )
        pin = _python_pin(root)
        metadata = read_toml(root, Path("pyproject.toml"))
        package = project_table(metadata, "project")
        tools = project_table(metadata, "tool")
        uv = project_table(tools, "uv")
        current = project_table(tools, "gzlite")
        legacy = project_table(tools, "gz-starter")
        if "verify" in current and "verify" in legacy:
            raise ValueError(
                "pyproject.toml: declare only one of tool.gzlite.verify or tool.gz-starter.verify"
            )
        settings = project_table(current if "verify" in current else legacy, "verify").copy()
        fixture_pyprojects = declared_artifact_paths(
            settings.pop("fixture_pyprojects", []), "fixture_pyprojects", paths
        )
        archived_markdown = declared_artifact_paths(
            settings.pop("archived_markdown", []), "archived_markdown", paths
        )
        suite_settings = settings.pop("additional_suites", [])
        selection = discovery_selection(root, settings)
        suites = additional_suites(
            root, selection, suite_settings, project_table(metadata, "dependency-groups")
        )
        if "workspace" in uv:
            raise ValueError("uv workspace is outside single-project verification support")
        validate_tool_configuration(root, tools, paths, fixture_pyprojects)
        floor = uv.get("required-version", ">=0.13.5")
        if not isinstance(floor, str) or not re.fullmatch(r">=\d+\.\d+\.\d+", floor):
            raise ValueError("pyproject.toml: tool.uv.required-version must declare a minimum")
        _validate_project_documents(root, paths, declared_readme(package, paths), archived_markdown)
        triggers = set(inventory.triggers)
        triggers.update(entry_points(package, paths))
        workflow_triggers, focused_workflow = _workflows(root, paths, pin, floor)
        triggers.update(workflow_triggers)
        focused_hook = _verify_hook_mode(
            root, triggers, selection, focused_workflow, local_focus=changed is not None
        )
        if suites:
            triggers.add(Path("pyproject.toml"))
        _check_lock(root)
        print(f"inspected {len(paths)} checkout paths", flush=True)
        for path in sorted(fixture_pyprojects):
            print(f"  fixture manifest: {path.as_posix()}", flush=True)
        for path in sorted(archived_markdown):
            print(f"  archived Markdown: {path.as_posix()}", flush=True)
        if triggers:
            print(
                "behavior required: " + ", ".join(path.as_posix() for path in sorted(triggers)),
                flush=True,
            )
            return run_adopter_tests(
                root,
                selection,
                inventory.paths,
                suites,
                parallel=focused_hook and changed is None,
                changed=changed,
            )
        for path in sorted(paths):
            print(f"  {path.as_posix()}")
        print("bootstrap PASS; product tests not applicable: pre-implementation")
        return 0
    except (LookupError, OSError, RuntimeError, ValueError) as error:
        print(f"verification blocked: {error}", file=sys.stderr)
        return 1
