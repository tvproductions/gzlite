"""Render a project as an earlier gz-starter commit's ``configure`` left it.

The fixtures come from the embedded release history only, so the gate needs no
git and no network. Each managed path of the snapshot is written with the
content the history says that commit's ``configure`` wrote, rendered with the
adopter's recorded revision. Host configuration has no template in the
history; it is rendered in the exact shape those releases produced for an
empty project (checked once against every tag's own ``configure``, see the
Task 10 report).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any
from unittest import TestCase
from unittest.mock import patch

from gzlite import cli
from gzlite.history import ManagedPath, Release


def assume_published_release(test: TestCase) -> None:
    """Use synthetic revisions in adoption behavior tests; release tests use Git."""
    test.enterContext(
        patch.object(
            cli, "require_tagged_release", side_effect=lambda *args, **kwargs: cli.bundle()
        )
    )


# Lock components as configure copied them from that commit's bundle.json. The
# names, repositories and defaults never changed; the revisions are fixtures.
FIXTURE_COMPONENTS = (
    {
        "name": "superpowers",
        "repository": "https://github.com/obra/superpowers",
        "release": "v0.0.1",
        "revision": "1" * 40,
        "status": "fixture",
        "enabled_by_default": True,
    },
    {
        "name": "superpowers-backplane",
        "repository": "https://github.com/tvproductions/superpowers-backplane",
        "release": "v0.0.1",
        "revision": "2" * 40,
        "status": "fixture",
        "enabled_by_default": False,
    },
    {
        "name": "gz-skills",
        "repository": "https://github.com/tvproductions/gz-skills",
        "release": "v0.0.1",
        "revision": "3" * 40,
        "status": "fixture",
        "enabled_by_default": True,
    },
)


def adr_working_source(release: Release, ref: str, mode: str) -> str:
    """What the fragment's working-policy placeholder became at that commit."""
    if mode == "local":
        return f"{release.state_directory}/architectural-decisions.md"
    return adr_url(release, ref)


def adr_url(release: Release, ref: str) -> str:
    assert release.adr_policy_url is not None
    return release.adr_policy_url.replace("{ref}", ref)


def fragment(release: Release, ref: str, mode: str = "link") -> str:
    text = release.fragment_template
    if release.adr_placeholders:
        text = text.replace(
            "{{ADR_POLICY_WORKING_SOURCE}}", adr_working_source(release, ref, mode)
        ).replace("{{ADR_POLICY_CANONICAL_URL}}", adr_url(release, ref))
    return text


def lock(
    release: Release,
    host: str,
    ref: str,
    *,
    mode: str = "link",
    components: tuple[dict[str, Any], ...] = FIXTURE_COMPONENTS,
) -> str:
    values: dict[str, object] = {
        "schema_version": 1,
        "starter": {"repository": release.origin, "version": release.version, "revision": ref},
        "components": [dict(part) for part in components],
    }
    if "adr_policy" in release.lock_keys:
        assert release.adr_policy_template is not None
        policy = {
            "mode": mode,
            "source_path": release.adr_policy_source,
            "source_sha256": hashlib.sha256(release.adr_policy_template.encode()).hexdigest(),
        }
        if mode == "local":
            policy["local_path"] = f"{release.state_directory}/architectural-decisions.md"
        values["adr_policy"] = policy
    if host != "codex":
        assert "host" in release.lock_keys
        values["host"] = host
    ordered = {key: values[key] for key in release.lock_keys if key in values}
    return json.dumps(ordered, indent=2) + "\n"


def host_config(
    release: Release,
    host: str,
    ref: str,
    components: tuple[dict[str, Any], ...] = FIXTURE_COMPONENTS,
) -> str:
    """The host configuration configure wrote into a project that had none."""
    catalog = release.marketplace
    native_parts = [(str(part["name"]), part["enabled_by_default"] is True) for part in components]
    if tuple(map(int, release.version.split("."))) >= (0, 16, 0):
        native_parts.append(("gzlite", True))
    if host == "codex":
        tables = [
            f"[marketplaces.{json.dumps(catalog)}]\n"
            f'source_type = "git"\nsource = "{release.origin}"\nref = "{ref}"'
        ]
        tables += [
            f"[plugins.{json.dumps(name + '@' + catalog)}]\nenabled = {str(enabled).lower()}"
            for name, enabled in native_parts
        ]
        return "\n" + "\n\n".join(tables) + "\n"
    if host == "claude":
        data = {
            "extraKnownMarketplaces": {
                catalog: {
                    "source": {"source": "git", "url": release.origin, "ref": ref},
                    "autoUpdate": False,
                }
            },
            "enabledPlugins": {name + "@" + catalog: enabled for name, enabled in native_parts},
        }
        return json.dumps(data, indent=2) + "\n"
    plugins = ["-" + part["name"] for part in components]
    plugins += [
        f"git+{part['repository']}.git#{part['revision']}"
        for part in components
        if part["enabled_by_default"]
    ]
    # The first merge wrote {"plugins": [...]}; the scope repair then replaced
    # the value in place, which leaves this two-level indentation.
    return '{\n  "plugins": ' + json.dumps(plugins, indent=2) + "\n}\n"


def _regular_fixture_file(
    release: Release,
    entry: ManagedPath,
    host: str,
    ref: str,
    mode: str,
    components: tuple[dict[str, Any], ...],
) -> str:
    path = entry.path
    if path == f"{release.state_directory}/bundle.lock.json":
        return lock(release, host, ref, mode=mode, components=components)
    if path in {"AGENTS.skills-first.md", "AGENTS-gzlite.MD"}:
        return fragment(release, ref, mode)
    if path == "AGENTS.md":
        return release.agents_md_template
    if release.update_skill and path.endswith(f"/skills/{release.update_skill}/SKILL.md"):
        assert release.update_skill_template is not None
        return release.update_skill_template
    if release.front_door_skill and path.endswith(f"/skills/{release.front_door_skill}/SKILL.md"):
        assert release.front_door_skill_template is not None
        return release.front_door_skill_template
    raise AssertionError(f"no fixture content rule for {entry}")


def managed_files(
    release: Release,
    host: str,
    ref: str | None = None,
    *,
    mode: str = "link",
    components: tuple[dict[str, Any], ...] = FIXTURE_COMPONENTS,
) -> dict[str, str]:
    """Every file configure wrote at ``release`` for ``host``, by relative path."""
    ref = ref or release.revision
    files: dict[str, str] = {}
    for entry in release.managed_entries(host):
        path, condition = entry.path, entry.condition
        if condition == "merged-if-exists":
            continue  # configure used it only when the project already had it
        if condition == "merged":
            files[path] = host_config(release, host, ref, components)
        elif condition == "adr-local":
            if mode == "local":
                assert release.adr_policy_template is not None
                files[path] = release.adr_policy_template
        else:
            files[path] = _regular_fixture_file(release, entry, host, ref, mode, components)
    return files


def render_adopter(
    root: Path,
    release: Release,
    host: str,
    ref: str | None = None,
    *,
    mode: str = "link",
    components: tuple[dict[str, Any], ...] = FIXTURE_COMPONENTS,
) -> dict[str, str]:
    """Write ``managed_files`` under ``root`` as bytes configure wrote (UTF-8, LF)."""
    files = managed_files(release, host, ref, mode=mode, components=components)
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode())
    return files
