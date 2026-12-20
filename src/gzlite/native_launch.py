"""Launch OpenCode with project-owned config instead of conflicting inherited plugins."""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from gzlite.native import UPDATE_SKILL_NAMES, configuration_path
from gzlite.native_json import document
from gzlite.paths import ADOPTER_FRAGMENT, HERE, space_free
from gzlite.runtime_settings import publisher_settings


def _merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Retain user preferences where the project has not selected another value."""
    result = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _merge(result[key], value)
        else:
            result[key] = value
    return result


def _reject_distinct_update_skills(root: Path, directories: list[Path], source: Path) -> None:
    for directory in directories:
        for name in UPDATE_SKILL_NAMES:
            copy = directory / name
            if os.path.lexists(copy) and copy.resolve() != (source / name).resolve():
                raise ValueError(
                    f"existing update skill at {copy.relative_to(root).as_posix()}; "
                    "use gzlite freshen or gzlite migrate to reconcile the copy"
                )


def _skill_paths(root: Path, skills: list[str]) -> list[str]:
    """Collect project and packaged skills while rejecting a distinct update-skill copy."""
    surfaces = (".claude/skills", ".agents/skills", ".opencode/skills")
    project_skills = [space_free(root / surface) for surface in surfaces]
    for directory in project_skills:
        if directory.is_dir() and str(directory) not in skills:
            skills.append(str(directory))
    source = HERE / "plugins/gzlite/skills"
    try:
        source = space_free(source)
    except ValueError as error:
        print(f"OpenCode will skip the packaged gzl-update skill: {error}", file=sys.stderr)
        return skills
    if source.is_dir():
        _reject_distinct_update_skills(root, project_skills, source)
        if str(source) not in skills:
            skills.append(str(source))
    return skills


def launch(project: Path, arguments: list[str]) -> int:
    """Isolate config for a private server without editing user settings or installs."""
    root = space_free(project).resolve(strict=True)
    path = root / configuration_path(root, "opencode")
    settings, _ = document(path.read_text(encoding="utf-8"))
    config_root = publisher_settings().opencode_config_dir
    inherited = {}
    for name in ("opencode.json", "opencode.jsonc"):
        user_file = space_free(config_root / name)
        if user_file.exists():
            inherited = _merge(inherited, document(user_file.read_text(encoding="utf-8"))[0])
    inherited.pop("plugins", None)
    inherited.pop("plugin", None)
    effective = _merge(inherited, settings)
    # OpenCode's project config switch also disables AGENTS.md discovery.
    project_instructions = {
        name: str(root / name)
        for name in ("AGENTS.md", ADOPTER_FRAGMENT)
        if (root / name).is_file()
    }
    if project_instructions:
        configured = [
            project_instructions.get(entry, entry) for entry in effective.get("instructions", [])
        ]
        effective["instructions"] = list(
            dict.fromkeys([*project_instructions.values(), *configured])
        )
    skills = _skill_paths(root, list(effective.get("skills", [])))
    if skills:
        effective["skills"] = skills
    if "--server" in arguments or any(arg.startswith("--server=") for arg in arguments):
        raise ValueError("project OpenCode must use its own server, not a shared server")
    if "service" in arguments:
        raise ValueError("project OpenCode must not change the user's background service")
    if any(
        arguments[i : i + 2] in (["plugin", "add"], ["plugin", "remove"])
        for i in range(len(arguments))
    ):
        raise ValueError("edit project plugin selections; do not use global plugin add/remove")
    env = os.environ.copy()
    env["OPENCODE_CONFIG_DIR"] = str(root / ".opencode")
    env["OPENCODE_CONFIG_PROJECT_DISABLE"] = "true"
    env["OPENCODE_CONFIG"] = str(path)
    env["OPENCODE_CONFIG_CONTENT"] = json.dumps(effective)
    command = ["opencode", *arguments]
    if (not arguments or arguments[0] != "serve") and "--standalone" not in arguments:
        command.append("--standalone")
    return subprocess.run(command, cwd=root, env=env, check=False).returncode
