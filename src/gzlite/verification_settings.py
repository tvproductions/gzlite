"""Fail closed on missing adopter settings or a failed Pydantic loader check."""

import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from gzlite.paths import space_free, validate_state_directory
from gzlite.settings_document import read_settings_document
from gzlite.verification_artifacts import entry_points, project_table, read_toml
from gzlite.verification_inventory import inventory_project

_REFERENCE = re.compile(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*:[A-Za-z_]\w*")
_DEPENDENCY = re.compile(r"\s*pydantic[-_.]+settings(?=\s|[<>=!~;@\[]|$)", re.IGNORECASE)
_WORKER = Path(__file__).with_name("settings_worker.py").resolve()


@dataclass(frozen=True)
class SettingsCheck:
    file: Path
    loader: object
    owner: Path


def settings_selection(metadata: dict[str, Any]) -> dict[str, Any]:
    tools = project_table(metadata, "tool")
    current = project_table(tools, "gzlite")
    legacy = project_table(tools, "gz-starter")
    if "verify" in current and "verify" in legacy:
        raise ValueError(
            "pyproject.toml: declare only one of tool.gzlite.verify or tool.gz-starter.verify"
        )
    selection = project_table(current if "verify" in current else legacy, "verify").copy()
    if "runtime_settings" in selection and "verify" in legacy:
        raise ValueError("declare runtime_settings in [tool.gzlite.verify]")
    return selection


def _checkout_file(raw: object, name: str, paths: set[Path]) -> Path:
    if not isinstance(raw, str) or any(char in raw for char in "*?\\:"):
        raise ValueError(f"{name}: expected an exact checkout-relative path to a regular file")
    match = next((path for path in paths if path.as_posix() == raw and path.name == name), None)
    if match is None:
        raise ValueError(f"{name}: required checkout file {raw!r} is missing or invalid")
    return match


def check_settings_file(
    root: Path, settings: dict[str, Any], paths: set[Path]
) -> SettingsCheck | None:
    """Consume settings declarations before interpreting the remaining test options."""
    if "runtime_settings" in settings:
        if settings.pop("runtime_settings") != "none":
            raise ValueError('tool.gzlite.verify.runtime_settings: expected "none"')
        conflicts = settings.keys() & {"settings_check", "settings_file", "settings_package"}
        if conflicts:
            raise ValueError("runtime_settings conflicts with " + ", ".join(sorted(conflicts)))
        return None
    file = _checkout_file(settings.pop("settings_file", "settings.json"), "settings.json", paths)
    read_settings_document(root / file)
    owner = _checkout_file(
        settings.pop("settings_package", "pyproject.toml"), "pyproject.toml", paths
    )
    return SettingsCheck(file, settings.pop("settings_check", None), owner)


def _declared_settings_package(root: Path, owner: Path) -> str:
    package = project_table(read_toml(root, owner), "project")
    name = package.get("name")
    if not isinstance(name, str) or not name:
        raise ValueError(f"{owner}: settings package must have a project name")
    dependencies = package.get("dependencies", [])
    if not isinstance(dependencies, list) or not any(
        isinstance(requirement, str) and _DEPENDENCY.match(requirement)
        for requirement in dependencies
    ):
        raise ValueError(
            f"{owner}: declare pydantic-settings in the configuring package dependencies"
        )
    return name


def _locked_package(root: Path, owner: Path) -> tuple[str, ...]:
    name = _declared_settings_package(root, owner)
    locked = read_toml(root, Path("uv.lock")).get("package", [])
    if not isinstance(locked, list) or not any(
        isinstance(entry, dict) and entry.get("name") == "pydantic-settings" for entry in locked
    ):
        raise ValueError("uv.lock: pydantic-settings must be resolved in the project lock")
    normalized = re.sub(r"[-_.]+", "-", name.casefold())
    local = [
        entry
        for entry in locked
        if isinstance(entry, dict)
        and entry.get("name") == normalized
        and any(
            entry.get("source") == {key: owner.parent.as_posix()}
            for key in ("editable", "virtual", "directory")
        )
    ]
    if len(local) != 1 or not any(
        isinstance(dependency, dict) and dependency.get("name") == "pydantic-settings"
        for dependency in local[0].get("dependencies", ())
    ):
        raise ValueError(f"uv.lock: {name} must directly resolve pydantic-settings")
    if owner == Path("pyproject.toml"):
        return ()
    return ("--package", name)


def check_settings_loader(root: Path, check: SettingsCheck) -> None:
    if not isinstance(check.loader, str) or not _REFERENCE.fullmatch(check.loader):
        raise ValueError(
            "tool.gzlite.verify.settings_check: declare the project's module:callable loader"
        )
    package = _locked_package(root, check.owner)
    with tempfile.TemporaryDirectory(prefix="gzl-settings-bytecode-") as cache:
        report = Path(cache) / "verified"
        result = subprocess.run(
            [
                "uv",
                "run",
                "--locked",
                "--project",
                str(root),
                "--managed-python",
                *package,
                "python",
                "-I",
                "-B",
                "-X",
                f"pycache_prefix={cache}",
                str(_WORKER),
                check.loader,
                str(root / check.file),
                str(report),
            ],
            cwd=root,
            capture_output=True,
            check=False,
        )
        verified = report.is_file()
    if result.returncode:
        reason = {
            2: "could not import the loader or validate the selected file",
            3: "loader must be defined in the configuring checkout",
            4: "loader did not return a Pydantic BaseSettings instance",
            5: "loader accepted a missing settings.json",
            6: "model must be defined in the configuring checkout",
        }.get(result.returncode, f"locked settings worker failed (exit {result.returncode})")
        raise ValueError(f"settings_check: {reason}")
    if not verified:
        raise ValueError("settings_check: locked worker did not confirm settings conformance")


def verify_settings_boundary(root: Path, check: SettingsCheck | None, *, implemented: bool) -> None:
    """Report the same settings outcome in both verification commands."""
    if check is None:
        print("settings not applicable")
    elif implemented:
        check_settings_loader(root, check)
        print("settings PASS; application loader reached")
    else:
        print("settings file PASS; application loader pending implementation")


def verify_settings_project(project: Path) -> int:
    """Run the same settings gate for adopters using other test workflows."""
    try:
        root = space_free(project).resolve(strict=True)
        if not root.is_dir() or project.is_symlink():
            raise ValueError("project must be an existing directory without a linked root")
        validate_state_directory(root)
        inventory = inventory_project(root, allow_member_environments=True)
        paths = set(inventory.paths)
        metadata = read_toml(root, Path("pyproject.toml"))
        check = check_settings_file(root, settings_selection(metadata), paths)
        implemented = bool(
            inventory.triggers or entry_points(project_table(metadata, "project"), paths)
        )
        verify_settings_boundary(root, check, implemented=implemented)
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"settings verification blocked: {error}", file=sys.stderr)
        return 1
