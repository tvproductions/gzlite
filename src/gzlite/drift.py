"""The drift rule's plan-building steps, shared by ``migrate`` and ``freshen``.

Both commands compare an adopter's managed files with what this release writes
and follow one rule (spec 5.1): carry forward what gzlite understands, replace
gzlite-owned files after saving each locally edited copy, and refuse what
cannot be read safely. ``Plan`` holds what every plan records and
``DriftBuilder`` the steps both commands take: saving a copy, choosing a
target, retargeting each configured host and retiring old update-skill copies.
"""

from __future__ import annotations

import contextlib
import os
import re
import tempfile
import tomllib
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from gzlite import cli, codex_native
from gzlite import migrate_hosts as hosts_config
from gzlite import migrate_legacy as legacy
from gzlite.codex_activation import SOURCE
from gzlite.history import History
from gzlite.native import COPIED_SKILL_SURFACES, UPDATE_SKILL_NAMES, project_json
from gzlite.native_identity import marketplace_name
from gzlite.paths import ADOPTER_FRAGMENT, LEGACY_FRAGMENT, MIGRATED_DIRECTORY, is_link

# Why a file was saved (the "why" of each replaced item).
EDITED = "edited"
RECORD = "record"
# How a configured host appears in a plan's ``carried`` list.
CARRIED_HOST = "host {host} ({path})"
NATIVE_FOLLOW_UP = (
    "Native skill discovery requires separate verification in a fresh session. "
    "Follow the host procedures in docs/adoption.md. On OpenCode, use gzlite run-opencode."
)
FINGERPRINT = re.compile(r"[0-9a-f]{64}\Z")
RENAMED_SKILLS = {
    "gzs-cross-platform-python": "gzs-cross-platform",
    "gzs-pythonic-pattern-detect": "gzs-idiomatic-pattern-detect",
    "gzs-pythonic-pattern-apply": "gzs-idiomatic-pattern-apply",
}
OLD_SKILL = re.compile(r"(?<![\w-])(?:" + "|".join(RENAMED_SKILLS) + r")(?![\w-])")
LEGACY_POINTER = re.compile(
    r"\A# Project agent instructions\r?\n\r?\n"
    rf"Read \[{re.escape(LEGACY_FRAGMENT)}\]\({re.escape(LEGACY_FRAGMENT)}\)"
    r" for this project's development stack\.(?=\r?\n|\Z)",
)


def _markdown_reference_findings(name: str, text: str) -> list[str]:
    findings = []
    if name != "AGENTS.md" and LEGACY_FRAGMENT in text:
        findings.append(f"{name}: review links from {LEGACY_FRAGMENT} to {ADOPTER_FRAGMENT}")
    findings.extend(
        f"{name}: update `{old}` to `{RENAMED_SKILLS[old]}` in project guidance"
        for old in sorted(set(OLD_SKILL.findall(text)))
    )
    return findings


def _markdown_paths(
    root: Path, unlinked: Callable[[Path], bool], walk_error: Callable[[OSError], None]
) -> list[Path]:
    docs = root / "docs"
    paths = [root / "AGENTS.md", root / "CLAUDE.md", root / "README.md"]
    if unlinked(docs) and docs.is_dir(follow_symlinks=False):
        for folder, directories, files in docs.walk(on_error=walk_error):
            directories[:] = [name for name in directories if unlinked(folder / name)]
            paths.extend(folder / name for name in files if name.lower().endswith(".md"))
    return sorted(paths)


def project_reference_findings(reader: legacy.Reader) -> list[str]:
    """Report stale references in project Markdown and fingerprint the inspected bytes."""
    root = reader.root
    docs = root / "docs"
    findings = []

    def unreadable(path: Path, error: Exception) -> None:
        """Record an optional Markdown scan failure with its project-relative path."""
        name = path.relative_to(root).as_posix()
        findings.append(f"{name}: review gz-skills references manually ({error})")

    def walk_error(error: OSError) -> None:
        """Report a directory that the traversal could not enumerate."""
        unreadable(Path(str(error.filename)) if error.filename else docs, error)

    def unlinked(path: Path) -> bool:
        """Allow ordinary entries and report metadata errors without traversing links."""
        try:
            return not is_link(path)
        except FileNotFoundError:
            return False
        except OSError as error:
            unreadable(path, error)
            return False

    for path in _markdown_paths(root, unlinked, walk_error):
        if not unlinked(path) or not path.is_file(follow_symlinks=False):
            continue
        name = path.relative_to(root).as_posix()
        try:
            data = reader.read(name)
        except (OSError, ValueError, cli.AdoptionError) as error:
            unreadable(path, error)
            continue
        findings.extend(_markdown_reference_findings(name, (data or b"").decode(errors="replace")))
    return sorted(findings)


@dataclass
class Plan:
    """What every drift plan records; ``reasons`` explains each planned write."""

    root: Path
    status: str
    to_version: str
    to_revision: str
    writes: dict[str, str] = field(default_factory=dict)
    deletes: list[str] = field(default_factory=list)
    directories: list[str] = field(default_factory=list)
    before: dict[str, bytes | None] = field(default_factory=dict)
    reasons: dict[str, str] = field(default_factory=dict)
    carried: list[str] = field(default_factory=list)
    replaced: list[dict[str, str]] = field(default_factory=list)
    findings: list[str] = field(default_factory=list)
    next: list[str] = field(default_factory=list)
    inputs: dict[str, bytes] = field(default_factory=dict)
    fingerprint: str | None = None

    def result(self) -> dict[str, Any]:
        """The command's JSON result."""
        raise NotImplementedError

    def finding(self, text: str) -> object:
        """One finding in the shape this command reports."""
        return text


def require_fingerprint(apply: bool, fingerprint: str | None) -> None:
    if apply and (fingerprint is None or not FINGERPRINT.fullmatch(fingerprint)):
        raise cli.AdoptionError(
            "--apply needs --fingerprint with the 64-hex fingerprint of a reviewed preview"
        )


def _planned_binding_report(
    plan: Plan, binding: codex_native.Binding | None, *, prepare_native: bool
) -> dict[str, Any] | None:
    report = binding.report() if binding else None
    if SOURCE in plan.before:
        if prepare_native:
            raise cli.AdoptionError(
                "commit the reviewed source update first, then run gzlite codex-activation "
                "separately; no files changed"
            )
        if report:
            report.update(status="pending", path=SOURCE, follow_up="gzlite codex-activation")
    return report


def apply_plan(
    plan: Plan,
    fingerprint: str | None,
    *,
    apply: bool,
    prepare_native: bool,
    replan: Callable[[], Plan],
    failed: str,
    done: str,
    allow_legacy: bool = False,
) -> dict[str, Any]:
    """Preview or apply, optionally holding rollback through fresh Codex discovery."""
    from gzlite.update_store import guard

    with guard(plan.root) if apply else contextlib.nullcontext():
        binding = _codex_binding(plan)
        report = _planned_binding_report(plan, binding, prepare_native=prepare_native)
        if prepare_native and not apply:
            raise cli.AdoptionError(
                "--prepare-native codex requires --apply and a reviewed fingerprint"
            )
        if prepare_native and not binding:
            raise cli.AdoptionError("the reviewed plan has no Codex binding; no files changed")
        if not apply or plan.fingerprint is None:
            if prepare_native:
                raise cli.AdoptionError(
                    "the project has no pending migration to apply; no files changed"
                )
            return {**plan.result(), "codex_native": report}
        _match_fingerprint(plan, fingerprint)
        if not prepare_native or binding is None:
            return {
                **_write_plan(plan, failed, done, allow_legacy),
                "codex_native": report,
            }

        with tempfile.TemporaryDirectory(prefix="gzlite-codex-outside-") as outside:
            session = codex_native.Preparation(binding, Path(outside).resolve())
            session.prepare()
            refreshed = replan()
            _match_fingerprint(refreshed, fingerprint)
            result = _write_plan(refreshed, failed, done, allow_legacy, verify=session.verify)
            result["next"] = [note for note in result["next"] if note != NATIVE_FOLLOW_UP]
            result["next"].append(
                "Verify pending hosts and the interactive desktop picker if used. See docs/adoption.md."
            )
            return {**result, "codex_native": session.report()}


def _codex_binding(plan: Plan) -> codex_native.Binding | None:
    """Read the binding from the same candidate bytes that the preview reviews."""
    path = SOURCE if SOURCE in plan.before else cli.HOST_PATHS["codex"]
    original = (plan.before.get(path) or b"").decode("utf-8")
    target = plan.writes.get(path, original)
    if not target:
        return None
    name = marketplace_name(plan.to_version)
    candidate = tomllib.loads(target)
    setting = candidate.get("marketplaces", {}).get(name)
    if setting is None:
        return None
    before = tomllib.loads(original)
    changes = any(before.get(key) != candidate.get(key) for key in ("marketplaces", "plugins"))
    changes = changes or any(p.startswith(".agents/skills/") for p in plan.deletes)
    return codex_native.Binding(
        plan.root, name, plan.to_version, plan.to_revision, setting, changes
    )


def _match_fingerprint(plan: Plan, fingerprint: str | None) -> None:
    if fingerprint != plan.fingerprint:
        raise cli.AdoptionError(
            "the fingerprint does not match the current plan; preview again and review it; "
            f"{legacy.UNCHANGED}"
        )


def _write_plan(
    plan: Plan,
    failed: str,
    done: str,
    allow_legacy: bool,
    *,
    verify: Callable[[], None] | None = None,
) -> dict[str, Any]:
    """Retain saved copies and report post-apply status independently of discovery."""
    try:
        left = cli._apply_writes(
            plan.root,
            {name: cli.check_path(plan.root, name) for name in plan.writes},
            plan.writes,
            plan.before,
            saved={item["path"]: item["saved_to"] for item in plan.replaced},
            confirm=(ADOPTER_FRAGMENT,) if LEGACY_FRAGMENT in plan.deletes else (),
            deletes=plan.deletes,
            directories=plan.directories,
            allow_legacy=allow_legacy,
            verify=verify,
        )
    except cli.RollbackIncomplete:
        raise
    except (cli.AdoptionError, OSError, ValueError) as error:
        kept = f"; the copies saved under {MIGRATED_DIRECTORY}/ were kept" if plan.replaced else ""
        raise cli.AdoptionError(
            f"{failed} failed and was rolled back ({error}){kept}; preview again"
        ) from error
    plan.status = done
    if left:
        plan.findings.append(
            "staged originals could not be removed: " + ", ".join(left) + "; delete "
            f"{cli.STAGING_DIRECTORY}/ by hand once nothing holds them open"
        )
    result = plan.result()
    try:
        result["post_apply_status"] = cli.status(plan.root)
    except (cli.AdoptionError, OSError, ValueError, KeyError) as error:
        result["post_apply_status"] = {"status": "unavailable", "error": str(error)}
        result["findings"].append(plan.finding(f"post-apply status could not run: {error}"))
    return result


class DriftBuilder[P: Plan]:
    """Accumulate one adopter's plan; subclasses add their command's own steps.

    ``saves_under`` is the folder copies are saved in. ``recorded_version`` and
    ``recorded_marketplace`` name the release whose entries are being replaced.
    """

    # How a ``record`` copy is described in the reason for saving it.
    record_label = "unchanged legacy state file"

    def __init__(
        self,
        plan: P,
        reader: legacy.Reader,
        lock: legacy.LegacyLock,
        *,
        saves_under: str,
        recorded_version: str,
        recorded_marketplace: str,
    ) -> None:
        self.plan = plan
        self.reader = reader
        self.lock = lock
        self.root = plan.root
        self.saves_under = saves_under
        self.recorded_version = recorded_version
        self.recorded_marketplace = recorded_marketplace
        self.saved: dict[str, str] = {}
        self.saved_from: dict[str, str] = {}
        self.delete_bytes: dict[str, bytes] = {}
        self.targets: dict[str, str] = {}
        self.replaceable: set[str] = set()
        self.parts = cli.bundle()["components"]
        self.native_parts = self.parts + cli.starter_plugins()
        self.current = cli.marketplace()

    def save(self, name: str, text: str, fate: str = "replaced", why: str = EDITED) -> str:
        """Plan a copy of ``name`` under ``saves_under``; it is never undone.

        ``why`` is ``edited`` (the bytes differ from what the recorded commit
        wrote, or it wrote no such file) or ``record`` (unchanged state, kept
        so the old lock's pins and keys stay readable).
        """
        saved_to = f"{self.saves_under}/{name}"
        existing = self.reader.read(saved_to)
        if existing is not None and existing != text.encode():
            # A copy kept by an earlier, rolled-back attempt is never overwritten.
            raise cli.AdoptionError(
                f"{saved_to} already holds a different saved copy; move it aside after "
                f"review; {legacy.UNCHANGED}"
            )
        what = "locally edited" if why == EDITED else self.record_label
        self.saved[saved_to] = text
        self.saved_from[name] = saved_to
        self.plan.reasons[saved_to] = f"saves the {what} {name} before it is {fate}"
        self.plan.replaced.append({"path": name, "saved_to": saved_to, "why": why})
        return saved_to

    def untouched(self, name: str, existing: str, payload: str) -> bool:
        """Whether ``existing`` is proven unedited; line endings never count."""
        return legacy.normalized(existing) == legacy.normalized(payload)

    def owned(self, name: str, payload: str, reason: str) -> None:
        """Replace a gzlite-owned file, first saving it unless it is proven untouched."""
        existing = self.reader.text(name)
        if existing is not None and not self.untouched(name, existing, payload):
            self.save(name, existing)
        self.target(name, payload, reason, True)

    def target(self, name: str, payload: str, reason: str, replaceable: bool = False) -> None:
        self.targets[name] = payload
        self.plan.reasons[name] = reason
        if replaceable:
            self.replaceable.add(name)

    def retire(
        self, name: str, expected: str | None, reason: str, record: bool = False
    ) -> str | None:
        """Stage removal and preserve locally edited files or requested records."""
        data = self.reader.read(name)
        if data is None:
            return None
        text = legacy.decode(name, data)
        edited = expected is None or legacy.normalized(text) != legacy.normalized(expected)
        saved = (
            self.save(name, text, "removed", EDITED if edited else RECORD)
            if edited or record
            else None
        )
        self.delete_bytes[name] = data
        self.plan.deletes.append(name)
        self.plan.reasons[name] = reason
        return saved if edited else None

    def fragment_targets(
        self, candidates: dict[str, str], *, recorded_legacy: bool, old_template: str | None
    ) -> None:
        """Reconcile the fragment and only the pointer the starter itself generated."""
        fragment = candidates[ADOPTER_FRAGMENT]
        reason = f"gzlite {self.plan.to_version} writes {ADOPTER_FRAGMENT}"
        if recorded_legacy:
            self.reader.read(ADOPTER_FRAGMENT)
            self.retire(LEGACY_FRAGMENT, old_template, f"renamed to {ADOPTER_FRAGMENT}")
            self.target(ADOPTER_FRAGMENT, fragment, reason)
        else:
            self.owned(ADOPTER_FRAGMENT, fragment, reason)
            if self.reader.read(LEGACY_FRAGMENT) is not None:
                self.plan.findings.append(f"{LEGACY_FRAGMENT}: review the remaining project file")

        name = "AGENTS.md"
        existing = self.reader.text(name)
        if existing is None:
            payload = candidates.get(name)
            if payload is not None:
                self.target(name, payload, f"add the pointer to {ADOPTER_FRAGMENT}")
            return
        updated = (
            LEGACY_POINTER.sub(
                lambda match: match[0].replace(LEGACY_FRAGMENT, ADOPTER_FRAGMENT), existing
            )
            if recorded_legacy
            else existing
        )
        if updated != existing:
            self.target(name, updated, f"update the generated pointer to {ADOPTER_FRAGMENT}", True)
        if LEGACY_FRAGMENT in updated or ADOPTER_FRAGMENT not in updated:
            self.plan.findings.append(
                f"{name}: review the project-owned instructions and link to {ADOPTER_FRAGMENT}"
            )

    def claude_local_check(self) -> None:
        """The check configure runs on Claude local settings, which it never writes."""
        text = self.reader.text(".claude/settings.local.json")
        if text is not None:
            ref = self.plan.to_revision
            project_json(text, "claude", ref, self.native_parts, self.current, retire=False)

    def host_reason(self) -> str:
        """Why each host's configuration is rewritten."""
        to = self.plan.to_version
        return (
            f"gzlite {to} retires the {self.recorded_marketplace} entries and adds "
            f"{self.current} with the {to} bundle"
        )

    def host_targets(
        self, configs: list[hosts_config.HostConfig], policy, working
    ) -> dict[str, str]:
        to, ref = self.plan.to_version, self.plan.to_revision
        found: dict[str, str] = {}
        for config in configs:
            paths = {
                config.path: cli.check_path(self.root, config.path),
                "AGENTS.md": cli.check_path(self.root, "AGENTS.md"),
            }
            candidates, _ = cli._configuration_candidates(
                paths,
                ref,
                config.host,
                policy=policy,
                working_policy=working,
                old_config=config.retired,
                carried=self.lock.extras,
            )
            payload = candidates[config.path]
            if config.original is not None and hosts_config.lost_comments(
                config.host, config.original, payload
            ):
                config.edits.append("local comments in removed starter entries")
            if config.edits and config.original is not None:
                saved = self.save(config.path, config.original)
                self.plan.findings.append(
                    f"{config.path}: starter entries differed from what {self.recorded_version} "
                    f"wrote ({'; '.join(config.edits)}); they were replaced by gzlite {to} "
                    f"entries and the original is saved at {saved}"
                )
                self.plan.findings += config.guidance(saved, self.current)
            self.plan.carried.append(CARRIED_HOST.format(host=config.host, path=config.path))
            self.plan.carried += config.carried
            self.target(config.path, payload, self.host_reason())
            if config.host == self.lock.host:
                found = candidates
        return found

    def _retire_update_skill(self, folder: str, skill: str, proofs: set[tuple[str, str]]) -> None:
        try:
            cli.check_path(self.root, f"{folder}/SKILL.md")
        except cli.AdoptionError as error:
            raise cli.AdoptionError(f"{error}; reconcile {folder} before continuing") from error
        if not (self.root / folder).is_dir():
            raise cli.AdoptionError(f"{folder} is not a directory; reconcile it by hand")
        names, directories = legacy.tree(self.root, folder)
        for name in names:
            text = self.reader.text(name)
            expected = (
                text
                if name == f"{folder}/SKILL.md"
                and text is not None
                and (skill, legacy.normalized(text)) in proofs
                else None
            )
            self.retire(name, expected, "gzl-update is now provided by the gzlite plugin")
        self.plan.directories.extend(directories)

    def retire_update_skills(self, history: History) -> list[str]:
        """Remove previously managed trees on either surface and save local edits."""
        proofs = {
            (snapshot["update_skill"], legacy.normalized(snapshot["update_skill_template"]))
            for snapshot in history.snapshots.values()
            if snapshot["update_skill"] and snapshot["update_skill_template"] is not None
        }
        retired = []
        for surface in COPIED_SKILL_SURFACES:
            for skill in UPDATE_SKILL_NAMES:
                folder = f"{surface}/{skill}"
                if not os.path.lexists(self.root / folder):
                    continue
                self._retire_update_skill(folder, skill, proofs)
                retired.append(folder)
        return retired
