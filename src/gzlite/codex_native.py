"""Prepare and verify one reviewed project binding through Codex's native interfaces."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tomllib
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from queue import Empty, Queue
from threading import Thread
from time import monotonic
from typing import Any, TextIO

from gzlite import cli
from gzlite.gitenv import clean_git_env
from gzlite.paths import is_link

SKILL_NAME = re.compile(r"^name:[ \t]+([a-zA-Z0-9_-]+)[ \t]*$", re.MULTILINE)
type Skill = tuple[str, Path]


@dataclass(frozen=True)
class Binding:
    """The candidate drawn from the reviewed migration plan."""

    root: Path
    name: str
    version: str
    revision: str
    setting: dict[str, str]
    changes_discovery: bool

    def report(self) -> dict[str, Any]:
        """Describe the planned binding before native discovery."""
        return {
            "marketplace": self.name,
            "source": self.setting["source"],
            "revision": self.revision,
            "changes_discovery": self.changes_discovery,
            "status": "pending" if self.changes_discovery else "unchanged",
        }


def _read_lines(stream: TextIO, lines: Queue[str | None]) -> None:
    """Read independently of the caller so it can bound every response wait."""
    try:
        with stream:
            for line in stream:
                lines.put(line)
    finally:
        lines.put(None)


def _reply(lines: Queue[str | None], request_id: int, method: str) -> dict[str, Any]:
    """Ignore notifications while waiting for the requested app-server response."""
    deadline = monotonic() + 20
    try:
        while monotonic() < deadline:
            line = lines.get(timeout=max(0, deadline - monotonic()))
            if line is None:
                break
            message = json.loads(line)
            if message.get("id") != request_id:
                continue
            if isinstance(result := message.get("result"), dict):
                return result
            break
    except (Empty, ValueError) as error:
        raise cli.AdoptionError(f"Codex app-server did not complete {method}: {error}") from error
    raise cli.AdoptionError(f"Codex app-server did not return a usable {method} result")


@dataclass(frozen=True)
class Discovery:
    """Effective project context and the enabled skills in a fresh process."""

    home: Path
    config: dict[str, Any]
    layers: list[dict[str, Any]]
    skills: frozenset[Skill]


def _inspect(binary: str, cwd: Path, overrides: tuple[str, ...] = ()) -> Discovery:
    """Start a new app server and ask it for effective settings and skill paths."""
    server = subprocess.Popen(
        [binary, "app-server", *overrides],
        cwd=cwd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        errors="strict",
    )
    assert server.stdin is not None and server.stdout is not None
    requests = server.stdin
    lines: Queue[str | None] = Queue()
    reader = Thread(target=_read_lines, args=(server.stdout, lines), daemon=True)
    reader.start()

    def send(method: str, params: dict[str, Any] | None = None, *, tag: int = 0) -> None:
        message: dict[str, Any] = {"method": method}
        if tag:
            message.update(id=tag, params=params)
        requests.write(json.dumps(message) + "\n")
        requests.flush()

    try:
        send("initialize", {"clientInfo": {"name": "gzlite", "version": "1"}}, tag=1)
        home = Path(_reply(lines, 1, "initialize")["codexHome"]).resolve()
        send("initialized")
        send("config/read", {"cwd": str(cwd), "includeLayers": True}, tag=2)
        config = _reply(lines, 2, "config/read")
        send("skills/list", {"cwds": [str(cwd)], "forceReload": True}, tag=3)
        entries = _reply(lines, 3, "skills/list")["data"]
        if len(entries) != 1 or entries[0]["errors"]:
            raise cli.AdoptionError(f"Codex reported skill discovery errors in {cwd}")
        skills = [
            (s["name"], Path(s["path"]).resolve()) for s in entries[0]["skills"] if s["enabled"]
        ]
        if len(skills) != len(set(skills)):
            raise cli.AdoptionError(f"Codex reported duplicate skill entries in {cwd}")
        return Discovery(home, config["config"], config["layers"], frozenset(skills))
    except (KeyError, TypeError, ValueError) as error:
        raise cli.AdoptionError(
            "Codex app-server returned an unsupported discovery response"
        ) from error
    finally:
        # Launch wrappers can leave a child holding both pipes after they exit.
        with suppress(BrokenPipeError):
            requests.close()
        try:
            server.wait(timeout=2)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=2)
        reader.join(timeout=2)


def _run(binary: str, args: list[str], cwd: Path) -> str:
    """Run one native command and retain its stdout for verification."""
    try:
        result = subprocess.run(
            [binary, *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="strict",
            env=clean_git_env() if binary == "git" else None,
            timeout=90,
            check=False,
        )
    except subprocess.SubprocessError:
        raise cli.AdoptionError(f"native {Path(binary).name} command failed") from None
    if result.returncode != 0:
        # Native diagnostics may quote config lines including private settings.
        raise cli.AdoptionError(f"native {Path(binary).name} command failed")
    return result.stdout


def _git_pin(path: Path, revision: str) -> None:
    """Require the checkout itself to have the full pin and unmodified tracked files."""
    observed = _run("git", ["rev-parse", "--show-toplevel", "HEAD"], path).splitlines()
    if (
        len(observed) != 2
        or Path(observed[0]).resolve() != path.resolve()
        or observed[1] != revision
    ):
        raise cli.AdoptionError(
            f"Codex cached checkout {path} does not match pinned revision {revision}"
        )
    if _run("git", ["status", "--porcelain", "--untracked-files=no"], path).strip():
        raise cli.AdoptionError(f"Codex cached checkout {path} has tracked files modified")


def _published_skills(plugin: str, source: Path, cache: Path) -> frozenset[Skill]:
    """Read the pinned Git inventory, including for the starter's copied plugin."""
    manifest = json.loads((source / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    folder = Path(manifest.get("skills", "skills"))
    if folder.is_absolute() or ".." in folder.parts:
        raise cli.AdoptionError(f"Codex plugin {plugin} has an unsupported skill path")
    entries = _run("git", ["ls-files", "-z", "--", folder.as_posix()], source).split("\0")
    skills: set[Skill] = set()
    for relative in map(Path, entries):
        if relative.name != "SKILL.md":
            continue
        frontmatter = (source / relative).read_text(encoding="utf-8").split("---\n", 2)
        match = SKILL_NAME.search(frontmatter[1]) if len(frontmatter) == 3 else None
        if not match or frontmatter[0]:
            raise cli.AdoptionError(f"Codex plugin {plugin} has an unsupported skill at {relative}")
        skills.add((f"{plugin}:{match[1]}", (cache / relative).resolve()))
    if not skills or len({name for name, _ in skills}) != len(skills):
        raise cli.AdoptionError(f"Codex plugin {plugin} has an empty or duplicate pinned inventory")
    return frozenset(skills)


def _sources(skills: frozenset[Skill]) -> list[dict[str, str]]:
    """Return the observed identities and paths in deterministic order."""
    return [{"name": name, "path": str(path)} for name, path in sorted(skills)]


class Preparation:
    """Keep the outside baseline and the plan's exact identities through apply."""

    def __init__(
        self,
        binding: Binding,
        outside: Path,
        *,
        release: dict[str, Any] | None = None,
        suppressions: tuple[str, ...] = (),
    ) -> None:
        """Capture outside state before any candidate preparation can affect it."""
        self.binding = binding
        self.outside = outside
        if outside.is_relative_to(binding.root):
            raise cli.AdoptionError("the Codex outside control must be outside the adopter")
        self.binary = shutil.which("codex") or ""
        if not self.binary:
            raise cli.AdoptionError(
                "Codex CLI is unavailable; no native preparation or files changed"
            )
        self.release = release
        if release is not None:
            self._nested()
        bundle = release if release is not None else cli.bundle()
        self.parts = bundle["components"] + bundle["starter_plugins"]
        self.catalog = self.binding.setting
        self.plugins = {f"{p['name']}@{binding.name}": p["enabled_by_default"] for p in self.parts}
        self.plugins.update(dict.fromkeys(suppressions, False))
        self.baseline = _inspect(self.binary, outside)
        self.cache = self.baseline.home / "plugins" / "cache" / binding.name
        self.snapshot = self.baseline.home / ".tmp" / "marketplaces" / binding.name
        self.locations = {
            part["name"]: self.cache
            / part["name"]
            / (part["release"].removeprefix("v") if "release" in part else self.binding.version)
            for part in self.parts
        }
        fields = ", ".join(f"{k}={json.dumps(v)}" for k, v in self.catalog.items())
        switches = [f"marketplaces.{binding.name}={{ {fields} }}"]
        switches.extend(
            f"plugins.{name}.enabled={json.dumps(enabled)}"
            for name, enabled in self.plugins.items()
        )
        self.overrides = tuple(value for switch in switches for value in ("-c", switch))
        self.refreshed = False
        self.prior = frozenset[Skill]()
        self.observed = frozenset[Skill]()

    def _in_project(self, output: Discovery) -> None:
        """Require Codex to report the intended trusted project in the same profile."""
        if (
            self.release is not None
            and output.home == self.baseline.home
            and not (self.binding.root / ".codex/config.toml").exists()
            and not any(layer["name"].get("type") == "project" for layer in output.layers)
        ):
            # No project layer exists on first bootstrap. Require explicit trust
            # in this exact native profile until ordinary discovery can prove it.
            with (output.home / "config.toml").open("rb") as stream:
                projects = tomllib.load(stream).get("projects", {})
            if projects.get(str(self.binding.root), {}).get("trust_level") == "trusted":
                return
        if output.home != self.baseline.home or not any(
            layer["name"].get("type") == "project"
            and Path(layer["name"]["dotCodexFolder"]).resolve() == self.binding.root / ".codex"
            and not layer.get("disabledReason")
            for layer in output.layers
        ):
            raise cli.AdoptionError("Codex did not load the trusted project's configuration layer")

    def _check_binding(self, output: Discovery) -> None:
        """Compare the effective marketplace and plugin settings with the reviewed plan."""
        self._in_project(output)
        catalog = (output.config.get("marketplaces") or {}).get(self.binding.name) or {}
        if any(catalog.get(key) != value for key, value in self.catalog.items()):
            raise cli.AdoptionError(
                f"Codex did not select the reviewed {self.binding.name} catalog"
            )
        plugins = output.config.get("plugins") or {}
        if any(
            (plugins.get(name) or {}).get("enabled") is not enabled
            for name, enabled in self.plugins.items()
        ):
            raise cli.AdoptionError("Codex activation differs from the reviewed project binding")

    def _outside_owns_target(self) -> bool:
        """Detect when refreshing this marketplace could affect another selection."""
        config = self.baseline.config
        marketplace = (config.get("marketplaces") or {}).get(self.binding.name)
        if marketplace and any(
            marketplace.get(key) != value for key, value in self.catalog.items()
        ):
            return True
        plugins = config.get("plugins") or {}
        return any(
            (plugins.get(name) or {}).get("enabled")
            for name in self.plugins
            if name.endswith("@" + self.binding.name)
        )

    def _prepare_snapshot(self) -> None:
        """Refresh missing components only after checking snapshot ownership."""
        missing = [
            p
            for p in self.parts
            if p["enabled_by_default"] and not self.locations[p["name"]].is_dir()
        ]
        if not self.snapshot.is_dir() or missing:
            if self._outside_owns_target():
                raise cli.AdoptionError(
                    "the Codex target is configured outside this project; refresh refused"
                )
            if self.snapshot.is_dir():
                _git_pin(self.snapshot, self.binding.revision)
                for part in self.parts:
                    if self.locations[part["name"]].is_dir():
                        self._checkout_source(part, self.locations[part["name"]])
            if not self._refresh() and missing:
                # Codex 0.174.0 skips plugin refresh if the catalog metadata already
                # matches. Change only the spelling of the same repository URL to
                # trigger its named refresh, then restore the canonical binding.
                source = self.catalog["source"].removesuffix(".git")
                override = f"marketplaces.{self.binding.name}.source={json.dumps(source)}"
                self._refresh(("-c", override))
                self._refresh()
            self.refreshed = True

    def prepare(self, *, verify_only: bool = False) -> None:
        """Verify the candidate through invocation-only settings before file apply."""
        target = self.binding.root
        ordinary = _inspect(self.binary, target)
        self._in_project(ordinary)
        if verify_only:
            self._check_binding(ordinary)
            self.observed = self._installed(target)
            self._check_skills(ordinary, unique=True)
            return
        project_plugins = {p["name"] for p in self.parts}
        if self.release is not None:
            # Temporary overrides retire only the previously selected project
            # identities. A duplicate from any other source must still fail.
            from gzlite.codex_activation import binding

            path = target / ".codex/config.toml"
            old = binding(target, path.read_bytes()) if path.exists() else None
            if old and old.name != self.binding.name:
                self._retire_prior(old.name)
        self.prior = frozenset(
            (n, path)
            for n, path in ordinary.skills
            if n.partition(":")[0] in project_plugins or n in ("gzl-update", "update-gz-template")
        )
        previous = (ordinary.config.get("marketplaces") or {}).get(self.binding.name)
        if previous and any(previous.get(key) != value for key, value in self.catalog.items()):
            raise cli.AdoptionError(
                "the reviewed Codex marketplace name is already bound to another source"
            )

        self._prepare_snapshot()

        candidate = _inspect(self.binary, target, self.overrides)
        self._check_binding(candidate)
        self.observed = self._installed(target, self.overrides)
        self._check_skills(candidate, unique=self.release is not None)
        if self.release is not None:
            nested = _inspect(self.binary, self._nested(), self.overrides)
            self._check_binding(nested)
            self._check_skills(nested, unique=True)
            if _inspect(self.binary, self.outside) != self.baseline:
                raise cli.AdoptionError("Codex discovery outside the project changed")
            self._in_project(_inspect(self.binary, target))

    def _retire_prior(self, name: str) -> None:
        """Never mask inherited activations that would return after switching."""
        inherited = self.baseline.config.get("plugins") or {}
        for part in self.parts:
            identity = f"{part['name']}@{name}"
            if identity in self.plugins:
                # The candidate itself already suppresses this identity.
                continue
            if (inherited.get(identity) or {}).get("enabled"):
                raise cli.AdoptionError("reconcile inherited prior Codex activation first")
            self.overrides += ("-c", f"plugins.{identity}.enabled=false")

    def _refresh(self, extra: tuple[str, ...] = ()) -> bool:
        """Refresh only the named marketplace and report whether Codex rebuilt it."""
        name = self.binding.name
        output = json.loads(
            _run(
                self.binary,
                ["plugin", "marketplace", "upgrade", name, "--json", *self.overrides, *extra],
                self.binding.root,
            )
        )
        if output.get("errors") != [] or output.get("selectedMarketplaces") != [name]:
            raise cli.AdoptionError("Codex did not complete the targeted marketplace refresh")
        return bool(output["upgradedRoots"])

    def _checkout_source(self, part: dict[str, Any], location: Path) -> Path:
        """Verify the installed checkout or copied files and return their Git source."""
        if "revision" in part:
            _git_pin(location, part["revision"])
            return location
        relative = part["source"]
        if not isinstance(relative, str):
            raise cli.AdoptionError("invalid local plugin source in the reviewed bundle")
        source = self.snapshot / relative
        _run(
            "git",
            ["diff", "--no-index", "--quiet", "--", str(source), str(location)],
            self.binding.root,
        )
        return source

    def _installed(self, cwd: Path, overrides: tuple[str, ...] = ()) -> frozenset[Skill]:
        """Verify native installation and derive the expected skills from the pinned trees."""
        name = self.binding.name
        _git_pin(self.snapshot, self.binding.revision)
        if self.release is not None:

            def read(relative: str) -> dict[str, Any]:
                return json.loads((self.snapshot / relative).read_bytes())

            if read("bundle.json") != self.release:
                raise cli.AdoptionError("Codex snapshot differs from the annotated release")
            cli.validate_documents(self.release, read)
        data = json.loads(
            _run(self.binary, ["plugin", "list", "--marketplace", name, "--json", *overrides], cwd)
        )
        installed = {entry["name"]: entry for entry in data["installed"]}
        if len(installed) != len(data["installed"]):
            raise cli.AdoptionError("Codex reported duplicate installed plugins")
        skills: set[Skill] = set()
        for part in self.parts:
            plugin = part["name"]
            enabled = part["enabled_by_default"]
            entry = installed.get(plugin)
            if entry is None and not enabled:
                continue
            location = self.locations[plugin]
            if (
                entry is None
                or entry.get("pluginId") != f"{plugin}@{name}"
                or entry.get("installed") is not True
                or entry.get("enabled") is not enabled
                or entry.get("version") != location.name
            ):
                raise cli.AdoptionError(
                    f"Codex did not report the reviewed installation of {plugin}@{name}"
                )
            source = entry["source"]
            if "revision" in part:
                if (
                    source.get("source") != "git"
                    or source.get("ref") != part["revision"]
                    or source.get("url", "").removesuffix(".git")
                    != part["repository"].removesuffix(".git")
                ):
                    raise cli.AdoptionError(
                        f"Codex advertised a different source for {plugin}@{name}"
                    )
            else:
                expected = self.snapshot / part["source"]
                if (
                    source.get("source") != "local"
                    or Path(source["path"]).resolve() != expected.resolve()
                ):
                    raise cli.AdoptionError(
                        f"Codex advertised a different source for {plugin}@{name}"
                    )
            checked = self._checkout_source(part, location)
            if enabled:
                skills.update(_published_skills(plugin, checked, location))
        return frozenset(skills)

    def _check_skills(self, output: Discovery, *, unique: bool) -> None:
        """Check selected paths and reject duplicates once the prior binding is retired."""
        from_cache = frozenset((n, p) for n, p in output.skills if p.is_relative_to(self.cache))
        if missing := self.observed - from_cache:
            raise cli.AdoptionError(
                "Codex did not discover pinned skills: " + ", ".join(sorted(n for n, _ in missing))
            )
        if extra := from_cache - self.observed:
            raise cli.AdoptionError(
                "Codex discovered unexpected skills: " + ", ".join(sorted(n for n, _ in extra))
            )
        if unique:
            names = {name for name, _ in self.observed}
            names.update(name.partition(":")[2] for name, _ in self.observed)
            if duplicates := {n for n, _ in output.skills - self.observed if n in names}:
                raise cli.AdoptionError(
                    "Codex discovered duplicate skills: " + ", ".join(sorted(duplicates))
                )
            namespaces = {part["name"] for part in self.parts}
            if any(n.partition(":")[0] in namespaces for n, _ in output.skills - self.observed):
                raise cli.AdoptionError("Codex discovered unexpected skills from another source")

    def _nested(self) -> Path:
        target = self.binding.root
        nested = target / "src"
        if os.path.lexists(nested) and is_link(nested):
            raise cli.AdoptionError("refusing a linked Codex probe directory")
        if not nested.is_dir(follow_symlinks=False):
            nested = target / ".codex"
        relative = f"{nested.name}/.codex/config.toml"
        if cli.check_path(target, relative).exists():
            raise cli.AdoptionError("reconcile competing nested Codex settings before discovery")
        return nested

    def verify(self) -> None:
        """Check the effective binding and outside control before closing rollback."""
        target = self.binding.root
        for cwd in (target, self._nested()):
            observed = _inspect(self.binary, cwd)
            self._check_binding(observed)
            self._check_skills(observed, unique=True)
        if self._installed(target) != self.observed:
            raise cli.AdoptionError("Codex installed sources changed during native verification")
        if _inspect(self.binary, self.outside) != self.baseline:
            raise cli.AdoptionError("Codex discovery outside the project changed")

    def report(self) -> dict[str, Any]:
        """Report the observed skill sources alongside the prior selection."""
        return {
            **self.binding.report(),
            "status": "verified",
            "refreshed": self.refreshed,
            "skills": sorted(name for name, _ in self.observed),
            "prior_sources": _sources(self.prior),
            "observed_sources": _sources(self.observed),
        }
