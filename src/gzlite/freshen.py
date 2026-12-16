"""``gzlite freshen``: bring a gzlite adopter to the running release (spec 5.0).

Freshen has three parts. Managed files (host configuration, lock, fragment,
update skill, ADR policy copy) move to this release under the drift rule;
component pins move to this release's bundle with no exceptions; doctrine
conformance that no managed file can fix is reported as findings, each citing
its source, and is never written.

The embedded history includes published gzlite releases known at build time.
A gzlite-owned file is judged "save unless proven untouched": it is unchanged
when it equals this release's target and replaced without a copy when it equals
what the recorded revision's snapshot
wrote (if the history has it) or this release's template rendered with the
recorded revision; otherwise it is saved under
``.gzlite/migrated/freshen-<12 hex of the recorded revision>/`` first. Text is
compared with line endings normalized. The lock is generated state: when it
changes, the old lock is kept as a record.

Every configured host is freshened, not only the lock's. Preview is the
default; ``--apply`` writes only when the recomputed fingerprint matches.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from gzlite import cli
from gzlite import migrate_hosts as hosts_config
from gzlite import migrate_legacy as legacy
from gzlite.drift import (
    CARRIED_HOST,
    EDITED,
    NATIVE_FOLLOW_UP,
    RECORD,
    DriftBuilder,
    Plan,
    apply_plan,
    project_reference_findings,
    require_fingerprint,
)
from gzlite.fingerprint import fingerprint as compute_fingerprint
from gzlite.history import Release, load_history
from gzlite.migrate import PROFILE
from gzlite.native_identity import STARTER_SOURCES, marketplace_name
from gzlite.paths import (
    ADOPTER_FRAGMENT,
    BUNDLE_LOCK,
    LEGACY_FRAGMENT,
    MIGRATED_DIRECTORY,
    STATE_DIRECTORY,
    validate_state_directory,
)

# The source cited by findings that are not doctrine (carried keys, host notes).
SPEC = "docs/superpowers/specs/2026-11-27-gzlite-rename-and-tool-split-design.md"
SOURCES = frozenset(STARTER_SOURCES)
# A catalog name no configuration uses: passed as the name to keep, it makes
# every starter catalog retire, including this release's own name when its
# entries were written for another revision.
RETIRE_ALL = ""
WORKFLOW = ".github/workflows/verify-python.yml"
ADR_0003 = "docs/decisions/ADR-0003-001-own-bootstrap-verification-in-the-starter.md"
# The verification extra's immutable source, as migrate and the adoption docs write it.
VERIFICATION_PIN = re.compile(
    r"gzlite\[verification\]\s*@\s*git\+(?:https://|ssh://git@)github\.com/"
    r"tvproductions/gzlite(?:\.git)?@([0-9a-fA-F]{40})"
)


@dataclass(frozen=True)
class Doctrine:
    """One doctrine check: ``check(root, ref)`` returns its findings' text."""

    check: Callable[[Path, str], list[str]]
    source: str


def _pyproject(root: Path) -> str | None:
    path = root / "pyproject.toml"
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else None


def _verification_workflow(root: Path, ref: str) -> list[str]:
    """Report absence of the canonical recipe independently of hosted CI."""
    if _pyproject(root) is None or (root / WORKFLOW).is_file():
        return []
    return [
        f"The canonical GZ Lite CI recipe at {WORKFLOW} is missing. For supported "
        "single-project CPython 3.14 adopters, see docs/adoption-workflow.md for the "
        "macOS/Windows and macOS/Linux recipes. Hosted results need separate evidence "
        "from the project's actual workflow runs."
    ]


def _verification_pin(root: Path, ref: str) -> list[str]:
    """The verification extra is pinned to the gzlite revision the lock records."""
    text = _pyproject(root) or ""
    return [
        f"pyproject.toml pins gzlite[verification] at {sha}, but the adoption is freshened to "
        f"{ref}; set that requirement to git+{cli.ORIGIN}@{ref} and run uv lock (freshen "
        "never edits pyproject.toml; relocking needs the network)"
        for sha in sorted({match[1].lower() for match in VERIFICATION_PIN.finditer(text)})
        if sha != ref
    ]


DOCTRINE = (
    Doctrine(_verification_workflow, ADR_0003),
    Doctrine(_verification_pin, ADR_0003),
)


@dataclass
class FreshenPlan(Plan):
    """Everything one freshen would change, and why."""

    from_version: str = ""
    from_revision: str = ""
    hosts: list[str] = field(default_factory=list)
    doctrine: list[dict[str, str]] = field(default_factory=list)
    prepare_native: bool = False
    modes: dict[str, int | None] = field(default_factory=dict)
    missing: set[str] = field(default_factory=set)
    retained_fragment: bool = False
    original: dict[str, bytes] = field(default_factory=dict, repr=False)
    stock: dict[str, bytes] = field(default_factory=dict, repr=False)

    def finding(self, text: str) -> dict[str, str]:
        return {"finding": text, "source": SPEC}

    def all_findings(self) -> list[dict[str, str]]:
        notes = [{"finding": text, "source": SPEC} for text in self.findings]
        notes += [
            {"finding": f"{item} is the project's own and is carried unchanged", "source": SPEC}
            for item in self.carried
        ]
        return notes + self.doctrine

    def changes(self) -> list[dict[str, str]]:
        return [{"path": n, "action": "write", "reason": self.reasons[n]} for n in self.writes]

    def fingerprinted(self) -> dict[str, Any]:
        """The plan as the fingerprint sees it: every change, payloads by hash."""
        return {
            "from": [self.from_version, self.from_revision],
            "to": [self.to_version, self.to_revision],
            "hosts": self.hosts,
            "writes": [
                [name, hashlib.sha256(payload.encode()).hexdigest()]
                for name, payload in self.writes.items()
            ],
            "deletes": self.deletes,
            "directories": self.directories,
            "replaced": self.replaced,
            "findings": self.all_findings(),
        }

    def result(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "from_version": self.from_version,
            "from_revision": self.from_revision,
            "to_version": self.to_version,
            "hosts": self.hosts,
            "writes": self.changes(),
            "deletes": [
                {"path": name, "action": "delete", "reason": self.reasons[name]}
                for name in self.deletes
            ],
            "directories": self.directories,
            "replaced": self.replaced,
            "findings": self.all_findings(),
            "next": self.next,
            "fingerprint": self.fingerprint,
        }


class _Builder(DriftBuilder[FreshenPlan]):
    """Accumulate the freshen plan; the methods run in order."""

    record_label = "recorded state file"

    def __init__(
        self,
        plan: FreshenPlan,
        reader: legacy.Reader,
        lock: legacy.LegacyLock,
        release: Release | None,
        recorded_fragment: str,
    ) -> None:
        super().__init__(
            plan,
            reader,
            lock,
            saves_under=f"{MIGRATED_DIRECTORY}/freshen-{lock.revision[:12]}",
            recorded_version=lock.version,
            recorded_marketplace=marketplace_name(lock.version),
        )
        self.proofs: dict[str, list[str]] = {ADOPTER_FRAGMENT: [recorded_fragment]}
        self.recorded_legacy = False
        self.old_fragment = None
        if release is not None:
            # The recorded revision's own snapshot, rendered with that revision.
            self.recorded_legacy = any(
                entry.path == LEGACY_FRAGMENT for entry in release.managed_entries(release.hosts[0])
            )
            fragment = legacy.release_fragment(release, lock.revision, lock.adr_mode)
            if self.recorded_legacy:
                self.old_fragment = fragment
            else:
                self.proofs[ADOPTER_FRAGMENT].append(fragment)
            adr = legacy.adr_copy_template(release, STATE_DIRECTORY, lock.adr_mode)
            if adr is not None:
                self.proofs[cli.ADR_POLICY_DESTINATION] = [adr]

    def untouched(self, name: str, existing: str, payload: str) -> bool:
        text = legacy.normalized(existing)
        candidates = [payload, *self.proofs.get(name, ())]
        return any(text == legacy.normalized(proof) for proof in candidates)

    def host_reason(self) -> str:
        if self.recorded_marketplace != self.current:
            return super().host_reason()
        to = self.plan.to_version
        return f"gzlite {to} points {self.current} at {self.plan.to_revision} with the {to} bundle"

    def pins(self) -> None:
        old = {part["name"]: part["revision"] for part in self.lock.components}
        new = {part["name"]: part["revision"] for part in self.parts}
        moved = [
            f"{name} {old.get(name, 'unpinned')} -> {new.get(name, 'removed')}"
            for name in sorted(set(old) | set(new))
            if old.get(name) != new.get(name)
        ]
        if moved:
            self.plan.findings.append(
                f"component pins move to the gzlite {self.plan.to_version} bundle: "
                + "; ".join(moved)
                + f"; the old lock is saved under {self.saves_under}/"
            )

    def managed_targets(self, candidates: dict[str, str], copies: dict[str, str]) -> None:
        to, ref = self.plan.to_version, self.plan.to_revision
        payload = candidates[BUNDLE_LOCK]
        existing = self.reader.text(BUNDLE_LOCK) or ""
        if legacy.normalized(existing) != legacy.normalized(payload):
            self.save(BUNDLE_LOCK, existing, why=RECORD)
            self.pins()
        self.target(
            BUNDLE_LOCK,
            payload,
            f"gzlite {to} records gzlite {to} at {ref}, the {to} component pins and the "
            "carried lock keys",
            replaceable=True,
        )
        self.plan.carried += [f"lock key {key}" for key in self.lock.extras]
        self.fragment_targets(
            candidates, recorded_legacy=self.recorded_legacy, old_template=self.old_fragment
        )
        for name, text in copies.items():
            self.owned(name, text, f"gzlite {to} local ADR policy copy")

    def finish(self) -> None:
        plan = self.plan
        # A file equal to its target apart from line endings is present, not written.
        candidates = {**self.saved, **self.targets}
        if plan.original:
            plan.stock = {name: payload.encode() for name, payload in candidates.items()}
            plan.missing = set(self.reader.missing)
        paths = {name: cli.check_path(self.root, name) for name in candidates}
        observed = dict.fromkeys(self.reader.missing) | self.reader.inputs
        plan.writes, plan.before, _ = cli._plan_writes(
            paths, candidates, self.replaceable, observed=observed
        )
        plan.before.update(self.delete_bytes)
        plan.inputs = dict(self.reader.inputs)
        to = plan.to_version
        if not (plan.writes or plan.deletes or plan.directories):
            plan.status = "current"
            plan.next.append(
                f"Managed repository files and pins match gzlite {to} at {plan.to_revision}."
            )
        elif any(item["why"] == EDITED for item in plan.replaced):
            plan.next.append(
                f"Review each file saved under {self.saves_under}/; carry any wanted "
                "local edits into project-owned files, then delete the copies."
            )
        plan.next.append(NATIVE_FOLLOW_UP)
        if plan.doctrine:
            plan.next.append(
                "Work the doctrine findings with Superpowers; each cites its source, and "
                "freshen never fixes them."
            )
        if plan.status != "current":
            plan.fingerprint = compute_fingerprint(plan.inputs, plan.fingerprinted())


def _doctrine(root: Path, ref: str) -> list[dict[str, str]]:
    return [
        {"finding": text, "source": entry.source}
        for entry in DOCTRINE
        for text in entry.check(root, ref)
    ]


def _check_provenance(data: bytes, release: Release, mode: str) -> None:
    lock = json.loads(data)
    if lock["starter"]["repository"] != release.origin or not release.adr_policy_template:
        raise cli.AdoptionError("recorded starter source or historical policy is uncertain")
    expected = {
        "mode": mode,
        "source_path": release.adr_policy_source,
        "source_sha256": hashlib.sha256(release.adr_policy_template.encode()).hexdigest(),
    }
    if mode == "local":
        expected["local_path"] = cli.ADR_POLICY_DESTINATION
    if lock.get("adr_policy") != expected:
        raise cli.AdoptionError("reconcile recorded ADR policy provenance before review")


def plan_freshen(project: Path, ref: str, *, reviewed: bool = False) -> FreshenPlan:
    """Read the adopter and plan the whole freshen, refusing what cannot be read safely."""
    cli.validate_bundle()
    if not cli.SHA.fullmatch(ref):
        raise cli.AdoptionError(
            "use a reviewed, published full gzlite commit SHA; moving branches are not pins"
        )
    root = cli._adoption_root(project)
    # Refuses legacy state (naming gzlite migrate) and staged leftovers.
    validate_state_directory(root)
    cli.require_tagged_release(ref, cli.template_version(), match_bundle=True)
    reader = legacy.Reader(root)
    data = reader.read(BUNDLE_LOCK)
    if data is None:
        raise cli.AdoptionError(
            f"no gzlite adoption: {BUNDLE_LOCK} is missing; adopt with gzlite configure; "
            f"{legacy.UNCHANGED}"
        )
    lock = legacy.parse_lock(BUNDLE_LOCK, data, SOURCES)
    history = load_history()
    release = history.release_for(lock.revision) if lock.revision in history.revisions else None
    plan = FreshenPlan(
        root,
        "preview",
        cli.template_version(),
        ref,
        from_version=lock.version,
        from_revision=lock.revision,
    )
    plan.findings += lock.notes
    mode = lock.adr_mode
    policy, copies, working = cli._policy_candidates(root, ref, mode, check_recorded=False)
    _, _, recorded = cli._policy_candidates(root, lock.revision, mode, check_recorded=False)
    builder = _Builder(plan, reader, lock, release, cli.render_fragment(lock.revision, recorded))
    if reviewed:
        if release is None or release.version != lock.version or builder.recorded_legacy:
            raise cli.AdoptionError("review requires exact history for the current fragment path")
        _check_provenance(data, release, mode)
        if reader.read(ADOPTER_FRAGMENT) is None or reader.read(LEGACY_FRAGMENT) is not None:
            raise cli.AdoptionError("review requires only the current managed fragment")
        # Never infer an original from today's template in reviewed mode.
        builder.proofs[ADOPTER_FRAGMENT] = builder.proofs[ADOPTER_FRAGMENT][1:]
        plan.original = {name: texts[0].encode() for name, texts in builder.proofs.items()}
        reader.read(WORKFLOW)
        reader.read("pyproject.toml")
    # Read only to refuse an unsupported profile; it is never written or invented.
    cli.profile_check(cli.check_path(root, PROFILE))
    reader.read(PROFILE)
    kept = builder.current if lock.revision == ref else RETIRE_ALL
    configs = hosts_config.host_configs(
        reader, lock, lock.version, builder.parts, kept, native_parts=builder.native_parts
    )
    plan.hosts = [config.host for config in configs]
    if "claude" in plan.hosts:
        builder.claude_local_check()
    retired = builder.retire_update_skills(history)
    cli._check_discovery(root, skip=retired)
    candidates = builder.host_targets(configs, policy, working)
    # Hosts are reported in ``hosts``; ``carried`` keeps only project-owned entries.
    listed = {CARRIED_HOST.format(host=c.host, path=c.path) for c in configs}
    plan.carried = [item for item in plan.carried if item not in listed]
    builder.managed_targets(candidates, copies)
    plan.doctrine = _doctrine(root, ref)
    plan.findings.extend(project_reference_findings(reader))
    builder.finish()
    return plan


def freshen(
    project: Path, *, apply: bool, fingerprint: str | None, ref: str, prepare_native: bool = False
) -> dict[str, Any]:
    """Preview the freshen, or apply it when ``fingerprint`` matches the plan."""
    require_fingerprint(apply, fingerprint)
    plan = plan_freshen(project, ref)
    return apply_plan(
        plan,
        fingerprint,
        apply=apply,
        prepare_native=prepare_native,
        replan=lambda: plan_freshen(project, ref),
        failed="freshen",
        done="freshened",
    )
