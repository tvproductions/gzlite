"""Build, save and revalidate exact-byte initialization plans."""

import base64
import binascii
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from gzlite.records.history import verify_sources
from gzlite.records.project import (
    MANAGED,
    SIDECARS,
    VIEWS,
    RecordsProject,
    safe_path,
)
from gzlite.records.schema import (
    empty_sidecars,
    exact,
    json_bytes,
    parse_sidecars,
    read_json,
    require,
)
from gzlite.records.transfer import (
    Transfer,
    byte_range,
    migrate_changelog,
    observe_sources,
    source_key,
    validate_transfer,
)
from gzlite.records.views import OPEN, render_views, sha

PLAN_FORMAT = "gzlite-records-plan/v1"


@dataclass(frozen=True, slots=True)
class InitPlan:
    """Validated candidate and the observations it depends on."""

    root: Path
    namespace: str
    starting: dict[Path, bytes | None]
    candidate: dict[Path, bytes]
    profile_sha256: str
    transfer: Transfer | None
    observations: dict[str, bytes]

    @property
    def payload(self) -> bytes:
        """Serialize the reviewed paths and observations in canonical path order."""
        return json_bytes(
            {
                "format": PLAN_FORMAT,
                "operation": "init",
                "root": str(self.root),
                "profile_sha256": self.profile_sha256,
                "namespace": self.namespace,
                "transfer": self.transfer,
                "observations": {
                    key: _encode(value) for key, value in sorted(self.observations.items())
                },
                "paths": {
                    path.as_posix(): {
                        "start": _pack(self.starting[path]),
                        "candidate": _pack(self.candidate[path]),
                    }
                    for path in MANAGED
                },
            }
        )

    @property
    def digest(self) -> str:
        """Identify the review plan by the hash of its serialized bytes."""
        return sha(self.payload)

    @property
    def archive(self) -> tuple[dict[str, Any], str] | None:
        """Expose the retained changelog and digest for the transaction manifest."""
        if self.transfer is None or self.transfer["changelog"] is None:
            return None
        archive = self.transfer["changelog"]["archive"]
        return archive, sha(self.observations[source_key(archive)])


def _encode(raw: bytes) -> str:
    return base64.b64encode(raw).decode("ascii")


def _pack(raw: bytes | None) -> dict[str, object] | None:
    """Bind a file's exact bytes and length or retain its original absence."""
    if raw is None:
        return None
    return {"bytes": _encode(raw), "length": len(raw), "sha256": sha(raw)}


def _decode(value: str) -> bytes:
    try:
        return base64.b64decode(value, validate=True)
    except (TypeError, ValueError, binascii.Error) as error:
        raise ValueError("invalid plan byte payload") from error


def _unpack(value: Any) -> bytes | None:
    """Verify decoded bytes against their recorded length and digest."""
    if value is None:
        return None
    exact(value, {"bytes", "length", "sha256"}, "plan path")
    raw = _decode(value["bytes"])
    require(_pack(raw) == value, "invalid plan path digest")
    return raw


def _seed_bytes(directory: Path) -> dict[Path, bytes]:
    """Read the six named sidecars from a caller-selected seed directory."""
    directory = safe_path(directory.absolute(), directory=True)
    require(
        {path.name for path in directory.iterdir()} == {path.name for path in SIDECARS.values()},
        "seed must contain exactly six canonical sidecars",
    )
    return {path: safe_path(directory / path.name).read_bytes() for path in SIDECARS.values()}


def _sidecars(values: Mapping[Path, bytes | None]) -> dict[Path, bytes]:
    return {path: raw for path in SIDECARS.values() if (raw := values[path]) is not None}


def _build(
    project: RecordsProject,
    namespace: str | None,
    starting: dict[Path, bytes | None],
    candidate: dict[Path, bytes],
    transfer: Transfer | None,
) -> InitPlan:
    """Combine validated sidecars, pinned observations and the rendered candidate."""
    snapshot = parse_sidecars(candidate)
    require(namespace is None or namespace == snapshot.namespace, "namespace differs from sidecars")
    observations = {}
    originals = dict(starting)
    changelog_path = VIEWS["changelog"]
    original = starting[changelog_path]
    if transfer is not None:
        validate_transfer(transfer, snapshot)
        observations = observe_sources(project, transfer)
        if transfer["changelog"] is not None:
            require(
                original is not None and OPEN not in original,
                "changelog transfer requires an unmarked source",
            )
            require(
                observations[source_key(transfer["changelog"]["source"])] == original,
                "STALE changelog before planning",
            )
            originals[changelog_path] = migrate_changelog(transfer, observations, snapshot)
    if original is not None and OPEN not in original:
        require(
            transfer is not None and transfer["changelog"] is not None,
            "PENDING existing changelog needs a reviewed transfer",
        )
    if not _sidecars(starting):
        for row in snapshot.groups["releases"]:
            history = row["history"]
            if history is not None:
                require(
                    transfer is not None and transfer["changelog"] is not None,
                    "historical publication requires a reviewed import",
                )
                assert transfer is not None
                archive = transfer["changelog"]["archive"]
                require(
                    source_key(history["source"]) == source_key(archive),
                    "historical release must refer to the retained changelog",
                )
                byte_range(history["source"]["record_id"], observations[source_key(archive)])
    observations = verify_sources(project, snapshot, observations)
    views = render_views(snapshot, originals)
    return InitPlan(
        project.root,
        snapshot.namespace,
        starting,
        {**candidate, **views},
        sha(project.profile()),
        transfer,
        observations,
    )


def build_plan(
    project: RecordsProject,
    namespace: str | None,
    seed: Path | None,
    transfer: Path | None,
) -> InitPlan | None:
    """Prepare a full candidate without changing any managed path."""
    starting = project.read_files()
    existing = _sidecars(starting)
    require(not existing or set(existing) == set(SIDECARS.values()), "PENDING partial sidecar set")
    supplied = _seed_bytes(seed) if seed is not None else None
    require(
        not existing or supplied is None or supplied == existing,
        "existing sidecars differ from seed",
    )
    require(bool(existing) or namespace is not None, "first initialization requires --namespace")
    candidate = existing or supplied or empty_sidecars(namespace or "")
    mapping = None if transfer is None else read_json(safe_path(transfer.absolute()).read_bytes())
    plan = _build(project, namespace, starting, candidate, mapping)
    if plan.starting == plan.candidate:
        return None
    require(not existing, "existing records need gzlite records render")
    return plan


def _exclusive_path(path: Path, *, directory: bool = False) -> Path:
    """Require a fresh output path with an existing safe parent."""
    path = safe_path(path.absolute(), directory=directory)
    require(path.parent.is_dir() and not path.exists(), f"preview destination must be new: {path}")
    return path


def write_preview(plan: InitPlan, output: Path, inspection: Path | None) -> str:
    """Create the local review plan and optional exact candidate tree."""
    output = _exclusive_path(output)
    require(
        output.resolve() not in {plan.root / path for path in MANAGED},
        "plan output is a managed path",
    )
    admin = (
        RecordsProject(plan.root, plan.root)
        .git("rev-parse", "--absolute-git-dir")
        .stdout.decode()
        .strip()
    )
    require(
        not output.resolve().is_relative_to(Path(admin)),
        "plan output is inside Git administration storage",
    )
    if plan.archive is not None:
        require(inspection is not None, "brownfield changelog preview requires --inspect-dir")
    if inspection is not None:
        inspection = _exclusive_path(inspection, directory=True)
        require(
            not inspection.resolve().is_relative_to(plan.root)
            and not inspection.resolve().is_relative_to(Path(admin))
            and output != inspection,
            "inspection destination must be outside the live checkout and Git storage",
        )
        inspection.mkdir(mode=0o700)
        for path, raw in plan.candidate.items():
            target = inspection / path
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(raw)
    descriptor = os.open(
        output, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600
    )
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(plan.payload)
    return plan.digest


def _read_plan(
    project: RecordsProject, path: Path, expected_sha256: str
) -> tuple[dict[str, Any], dict[Path, bytes | None], dict[Path, bytes]]:
    """Read only the exact approved init plan for this checkout and profile."""
    raw = safe_path(path.absolute()).read_bytes()
    expected = expected_sha256.removeprefix("sha256:")
    require(
        bool(re.fullmatch(r"[a-f0-9]{64}", expected)) and sha(raw) == expected,
        "reviewed plan digest differs",
    )
    data = read_json(raw)
    exact(
        data,
        {
            "format",
            "operation",
            "root",
            "profile_sha256",
            "namespace",
            "transfer",
            "observations",
            "paths",
        },
        "init plan",
    )
    require(
        data["format"] == PLAN_FORMAT
        and data["operation"] == "init"
        and data["root"] == str(project.root),
        "plan belongs to a different operation or checkout",
    )
    require(sha(project.profile()) == data["profile_sha256"], "STALE lite profile")
    exact(data["paths"], {path.as_posix() for path in MANAGED}, "plan paths")
    starting: dict[Path, bytes | None] = {}
    candidate: dict[Path, bytes] = {}
    for relative in MANAGED:
        item = data["paths"][relative.as_posix()]
        exact(item, {"start", "candidate"}, "plan path")
        starting[relative] = _unpack(item["start"])
        result = _unpack(item["candidate"])
        require(result is not None, f"plan omits candidate {relative}")
        assert result is not None
        candidate[relative] = result
    return data, starting, candidate


def recheck_plan(project: RecordsProject, path: Path, expected_sha256: str) -> InitPlan:
    """Refuse stale observations and reconstruct the exact approved candidate."""
    data, starting, candidate = _read_plan(project, path, expected_sha256)
    live = project.read_files()
    if live == candidate and data["transfer"] is None:
        snapshot = parse_sidecars(_sidecars(candidate))
        verify_sources(project, snapshot)
        require(
            render_views(snapshot, candidate) == {key: candidate[key] for key in VIEWS.values()},
            "installed candidate has invalid generated views",
        )
        return InitPlan(
            project.root, data["namespace"], live, candidate, data["profile_sha256"], None, {}
        )
    require(live == starting, "STALE live managed paths; preview again")
    require(not _sidecars(starting), "existing records need gzlite records render")
    plan = _build(project, data["namespace"], starting, _sidecars(candidate), data["transfer"])
    require(
        plan.candidate == candidate and plan.digest == expected_sha256.removeprefix("sha256:"),
        "STALE candidate or observations; preview again",
    )
    return plan
