"""Strict JSON snapshots and their cross-record references."""

import json
import re
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from gzlite.records.project import SIDECARS

FORMAT = "gzlite-records/v1"
CATEGORIES = ("added", "changed", "deprecated", "removed", "fixed", "security", "other")
STATES = (
    "backlog",
    "designing",
    "ready",
    "active",
    "blocked",
    "review",
    "completed",
    "not-planned",
)
KINDS = {
    "requirements": "requirement",
    "backlog": "work-item",
    "roadmap": "milestone",
    "work": "execution",
    "releases": "release",
    "changelog": "change-entry",
}
# Every field is required. '?' allows null, '*' allows an array and '+' requires
# a nonempty array. References are resolved against the complete snapshot.
SHAPES = {
    "requirement": "title:t statement:t authority:s approvals:*s constraints:*t criteria:+criterion",
    "work-item": "title:t objective:t kind:kind in_scope:+t out_of_scope:*t criteria:+criterion "
    "coverage:*coverage parent:?work-item depends_on:*work-item priority:priority "
    "state:state lifecycle_evidence:*s block:?block closure_reason:?t origins:*s",
    "milestone": "title:t capability:t outcomes:*outcome forecast:?release deferrals:*deferral",
    "execution": "outcome:outcome plan:s approval:s tasks:+task blockers:*blocker evidence:*s continuation:?t",
    "release": "version:t baseline:?release state:release_state impact:?impact rationale:?t members:*outcome "
    "gates:*gate publication:?publication history:?history",
    "change-entry": "category:category summary:summary release:?release position:n work:*work-item evidence:*s origin:?s",
    "criterion": "id:id statement:t",
    "coverage": "requirement:requirement criterion_id:id contribution:t integration_owner:?outcome",
    "block": "reason:t resume_state:state",
    "deferral": "scope:t reason:t revisit:t",
    "task": "id:id statement:t state:task_state",
    "blocker": "task_id:id reason:t resume:t",
    "gate": "id:id statement:t verdict:verdict inputs:*s evaluation:?s",
    "publication": "approval:s tag:s channels:+s",
    "history": "source:s publication:s position:n",
    "s": "locator:t revision:?revision record_id:?t availability:availability",
}
ENUMS = {
    "state": STATES,
    "kind": ("capability", "outcome", "gate", "external-boundary"),
    "priority": ("low", "normal", "high", "urgent"),
    "task_state": ("pending", "in-progress", "blocked", "done"),
    "release_state": ("selected", "published", "withdrawn"),
    "impact": ("patch", "minor", "major"),
    "category": CATEGORIES,
    "availability": ("available", "unavailable", "redacted"),
    "verdict": ("SATISFIED", "UNSATISFIED", "UNKNOWN"),
}
PATTERNS = {
    "id": r"[A-Z][A-Z0-9-]{0,63}",
    "namespace": r"[a-z][a-z0-9-]{0,63}",
    "revision": r"(?:git-(?:commit|blob):(?:[a-f0-9]{40}|[a-f0-9]{64})|sha256:[a-f0-9]{64})",
}
SEMVER = r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}"


def require(condition: bool, message: str) -> None:
    """Stop with a domain diagnostic when an input contract fails."""
    if not condition:
        raise ValueError(message)


def json_bytes(value: Any) -> bytes:
    """Serialize readable UTF-8 JSON with a final LF."""
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def read_json(raw: bytes) -> Any:
    """Decode strict UTF-8 JSON and refuse duplicate keys or nonfinite constants."""

    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in items:
            require(key not in result, f"duplicate JSON key {key}")
            result[key] = value
        return result

    def invalid(value: str) -> None:
        raise ValueError(f"invalid JSON constant {value}")

    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=invalid)


def exact(value: Any, keys: set[str], context: str) -> None:
    """Reject additional or missing object fields before reading their values."""
    require(
        isinstance(value, dict) and set(value) == keys,
        f"{context}: expected fields {', '.join(sorted(keys))}",
    )


@dataclass(frozen=True, slots=True)
class Snapshot:
    namespace: str
    groups: dict[str, list[dict[str, Any]]]
    records: dict[str, dict[str, Any]]


def empty_sidecars(namespace: str) -> dict[Path, bytes]:
    """Build the six empty envelopes for a new project namespace."""
    require(bool(re.fullmatch(PATTERNS["namespace"], namespace)), "invalid namespace")
    return {
        path: json_bytes(dict(format=FORMAT, artifact=name, namespace=namespace, records=[]))
        for name, path in SIDECARS.items()
    }


def _reference(value: Any, rule: str, snapshot: Snapshot, context: str) -> None:
    """Resolve a typed record reference inside its own project namespace."""
    exact(value, {"namespace", "id"}, context)
    key = value["id"]
    require(
        isinstance(key, str) and value["namespace"] == snapshot.namespace,
        f"{context}: wrong reference namespace or ID",
    )
    target = snapshot.records.get(key)
    if rule == "outcome":
        valid = (
            target is not None and target["type"] == "work-item" and target.get("kind") == "outcome"
        )
    else:
        valid = target is not None and target["type"] == rule
    require(valid, f"{context}: unresolved {rule} reference {key}")


def _source(value: dict[str, Any], context: str) -> None:
    """Validate the source locator and require a revision for available evidence."""
    locator = value["locator"]
    remote = locator.startswith("https://") and len(locator) > 8
    local = (
        bool(locator)
        and not any(token in locator for token in (":", "\\"))
        and not locator.startswith("/")
        and ".." not in locator.split("/")
    )
    require(remote or local, f"{context}: invalid source locator")
    require(
        value["availability"] != "available" or value["revision"] is not None,
        f"{context}: available source needs a revision",
    )


def validate_text(value: Any, *, multiline: bool, context: str) -> None:
    """Reject empty or unsafe text while allowing imported Markdown line breaks."""
    require(isinstance(value, str) and bool(value.strip()), f"{context}: expected nonblank text")
    allowed = "\n\t" if multiline else ""
    require(
        not any(
            (ord(char) < 32 or 127 <= ord(char) < 160) and char not in allowed for char in value
        ),
        f"{context}: control character",
    )
    value.encode("utf-8")


def _validate_array(value: Any, rule: str, snapshot: Snapshot, context: str) -> None:
    require(
        isinstance(value, list) and (rule[0] == "*" or bool(value)), f"{context}: invalid array"
    )
    seen: set[bytes] = set()
    for item in value:
        key = json.dumps(item, sort_keys=True, allow_nan=False).encode()
        require(key not in seen, f"{context}: duplicate array member")
        seen.add(key)
        _validate(item, rule[1:], snapshot, context)


def _validate_field(value: Any, rule: str, snapshot: Snapshot, context: str) -> None:
    if rule in ENUMS:
        require(value in ENUMS[rule], f"{context}: invalid {rule}")
    elif rule in PATTERNS:
        require(
            isinstance(value, str) and bool(re.fullmatch(PATTERNS[rule], value)),
            f"{context}: invalid {rule}",
        )
    elif rule in ("t", "summary"):
        validate_text(value, multiline=rule == "summary", context=context)
    elif rule == "n":
        require(type(value) is int and value > 0, f"{context}: expected positive integer")
    elif rule in KINDS.values() or rule == "outcome":
        _reference(value, rule, snapshot, context)
    else:
        _fields(value, rule, snapshot, context)
        if rule == "s":
            _source(value, context)


def _validate(value: Any, rule: str, snapshot: Snapshot, context: str) -> None:
    """Apply the field rule and resolve nested records against the snapshot."""
    prefix = rule[0]
    if prefix == "?":
        if value is not None:
            _validate(value, rule[1:], snapshot, context)
    elif prefix in "*+":
        _validate_array(value, rule, snapshot, context)
    else:
        _validate_field(value, rule, snapshot, context)


def _fields(
    value: Any, rule: str, snapshot: Snapshot, context: str, *, record: bool = False
) -> None:
    """Require the exact fields for a record or nested schema object."""
    fields = dict(item.split(":") for item in SHAPES[rule].split())
    exact(value, set(fields) | ({"type", "id"} if record else set()), context)
    for name, field_rule in fields.items():
        _validate(value[name], field_rule, snapshot, f"{context}.{name}")


def _ids(items: list[dict[str, Any]], context: str) -> set[str]:
    """Return the unique IDs for one parent record's nested entries."""
    ids = {str(item["id"]) for item in items}
    require(len(ids) == len(items), f"{context}: duplicate nested ID")
    return ids


def _available(source: dict[str, Any] | None) -> bool:
    return source is not None and bool(source["availability"] == "available")


def _check_backlog_cycles(graph: dict[str, list[str]]) -> None:
    """Remove satisfied edges and identify records left in a cycle."""
    pending = {key: set(links) for key, links in graph.items()}
    while pending:
        ready = {key for key, links in pending.items() if not links}
        require(bool(ready), f"backlog cycle: {', '.join(sorted(pending))}")
        pending = {key: links - ready for key, links in pending.items() if key not in ready}


def _backlog_lifecycle(item: dict[str, Any]) -> None:
    key, state = item["id"], item["state"]
    require((item["block"] is not None) == (state == "blocked"), f"{key}: invalid block")
    if item["block"] is not None:
        require(
            item["block"]["resume_state"] not in ("blocked", "completed", "not-planned"),
            f"{key}: invalid resume state",
        )
    terminal = state in ("completed", "not-planned")
    require((item["closure_reason"] is not None) == terminal, f"{key}: invalid closure reason")
    require(
        not (terminal or state in ("ready", "active", "review"))
        or bool(item["lifecycle_evidence"]),
        f"{key}: missing lifecycle evidence",
    )


def _backlog(snapshot: Snapshot) -> None:
    """Validate lifecycle evidence, coverage owners, and both backlog graphs."""
    edges: dict[str, dict[str, list[str]]] = {"parent": {}, "depends_on": {}}
    coverage: dict[tuple[str, str], list[tuple[str, str | None]]] = defaultdict(list)
    for item in snapshot.groups["backlog"]:
        key = item["id"]
        _ids(item["criteria"], key)
        _backlog_lifecycle(item)
        edges["parent"][key] = [] if item["parent"] is None else [item["parent"]["id"]]
        edges["depends_on"][key] = [ref["id"] for ref in item["depends_on"]]
        seen: set[tuple[str, str]] = set()
        for row in item["coverage"]:
            requirement, criterion = row["requirement"]["id"], row["criterion_id"]
            pair = (requirement, criterion)
            require(
                pair not in seen
                and criterion in _ids(snapshot.records[requirement]["criteria"], requirement),
                f"{key}: invalid criterion coverage",
            )
            seen.add(pair)
            owner = row["integration_owner"]
            coverage[pair].append((key, None if owner is None else owner["id"]))
    for graph in edges.values():
        _check_backlog_cycles(graph)
    for pair, contributors in coverage.items():
        owners = {owner for _, owner in contributors}
        require(
            len(owners) == 1 and (len(contributors) == 1 or None not in owners),
            f"{pair}: inconsistent integration owner",
        )


def _execution(snapshot: Snapshot) -> None:
    """Match execution blockers to their tasks and verify plan source identities."""
    outcomes: set[str] = set()
    for item in snapshot.groups["work"]:
        outcome = item["outcome"]["id"]
        require(outcome not in outcomes, f"duplicate execution for {outcome}")
        outcomes.add(outcome)
        _ids(item["tasks"], item["id"])
        blocked = {task["id"] for task in item["tasks"] if task["state"] == "blocked"}
        require(
            blocked == {row["task_id"] for row in item["blockers"]},
            f"{item['id']}: blockers do not match tasks",
        )
        require(
            _available(item["plan"]) and _available(item["approval"]),
            f"{item['id']}: unpinned plan or approval",
        )


def _version(value: str) -> tuple[int, ...] | None:
    return tuple(map(int, value.split("."))) if re.fullmatch(SEMVER, value) else None


def _ordinary_release(item: dict[str, Any]) -> None:
    """Validate current release scope and gate evidence required for publication."""
    key, state, publication = item["id"], item["state"], item["publication"]
    require(
        _version(item["version"]) is not None
        and bool(item["members"] and item["gates"] and item["impact"] and item["rationale"]),
        f"{key}: incomplete release scope",
    )
    require(
        (publication is not None) == (state == "published"),
        f"{key}: invalid release publication",
    )
    if publication is not None:
        require(
            all(
                _available(ref)
                for ref in (
                    publication["approval"],
                    publication["tag"],
                    *publication["channels"],
                )
            )
            and all(gate["verdict"] == "SATISFIED" for gate in item["gates"]),
            f"{key}: publication lacks acceptance",
        )


def _release_baseline(item: dict[str, Any], base: dict[str, Any]) -> None:
    """Verify relative ordering of a release and its published baseline."""
    history = item["history"]
    require(
        base["id"] != item["id"] and base["state"] == "published",
        f"{item['id']}: invalid release baseline",
    )
    if history is None:
        previous, current = _version(base["version"]), _version(item["version"])
        ordered = previous is not None and current is not None and previous < current
    else:
        ordered = base["history"] is not None and base["history"]["position"] > history["position"]
    require(ordered, f"{item['id']}: invalid release baseline")


def _release_gates(item: dict[str, Any]) -> None:
    key = item["id"]
    _ids(item["gates"], key)
    for gate in item["gates"]:
        if gate["verdict"] == "UNKNOWN":
            require(gate["evaluation"] is None, f"{key}: UNKNOWN gate has evaluation")
        else:
            require(
                bool(gate["inputs"])
                and all(_available(ref) for ref in gate["inputs"])
                and _available(gate["evaluation"]),
                f"{key}: gate lacks pinned evidence",
            )


def _releases(snapshot: Snapshot) -> None:
    """Check release uniqueness, membership, history and exact-input gate claims."""
    versions: set[str] = set()
    members: set[str] = set()
    positions: set[int] = set()
    selected = 0
    for item in snapshot.groups["releases"]:
        key, label, history = item["id"], item["version"], item["history"]
        state, publication = item["state"], item["publication"]
        selected += state == "selected"
        require(
            label not in versions and selected <= 1,
            f"{key}: duplicate release version or selection",
        )
        versions.add(label)
        if history is not None:
            require(
                state == "published"
                and publication is None
                and _available(history["source"])
                and _available(history["publication"]),
                f"{key}: invalid historical publication",
            )
            require(history["position"] not in positions, f"{key}: duplicate historical position")
            positions.add(history["position"])
        else:
            _ordinary_release(item)
        if item["baseline"] is not None:
            _release_baseline(item, snapshot.records[item["baseline"]["id"]])
        if state in ("selected", "published"):
            ids = {ref["id"] for ref in item["members"]}
            require(not (members & ids), f"{key}: duplicate release membership")
            members.update(ids)
        _release_gates(item)


def _changelog(snapshot: Snapshot) -> None:
    """Validate per-release ordering, historical origins and published grouping."""
    positions: set[tuple[str | None, int]] = set()
    origins: set[tuple[str, str, str]] = set()
    for item in snapshot.groups["changelog"]:
        key, origin, reference = item["id"], item["origin"], item["release"]
        release = None if reference is None else reference["id"]
        require(
            release is None or snapshot.records[release]["state"] == "published",
            f"{key}: changelog requires a published release",
        )
        position = (release, item["position"])
        require(position not in positions, f"{key}: duplicate changelog position")
        positions.add(position)
        if origin is None:
            require(
                release is None or snapshot.records[release]["history"] is None,
                f"{key}: historical changelog entry needs an archived origin",
            )
            _validate(item["summary"], "t", snapshot, key)
        else:
            location = (origin["locator"], origin["revision"], origin["record_id"])
            require(
                _available(origin)
                and bool(re.fullmatch(r"bytes:[0-9]+-[0-9]+", origin["record_id"] or ""))
                and location not in origins,
                f"{key}: invalid or duplicate changelog origin",
            )
            origins.add(location)


def parse_sidecars(files: Mapping[Path, bytes]) -> Snapshot:
    """Validate all six envelopes, record shapes and local relationships."""
    require(set(files) == set(SIDECARS.values()), "expected six canonical sidecars")
    namespace: str | None = None
    groups: dict[str, list[dict[str, Any]]] = {}
    records: dict[str, dict[str, Any]] = {}
    for artifact, path in SIDECARS.items():
        data = read_json(files[path])
        exact(data, {"format", "artifact", "namespace", "records"}, str(path))
        require(
            data["format"] == FORMAT
            and data["artifact"] == artifact
            and isinstance(data["records"], list),
            f"{path}: invalid envelope",
        )
        name = data["namespace"]
        require(
            isinstance(name, str)
            and bool(re.fullmatch(PATTERNS["namespace"], name))
            and namespace in (None, name),
            f"{path}: invalid or conflicting namespace",
        )
        namespace = name
        groups[artifact] = data["records"]
        for item in data["records"]:
            require(
                isinstance(item, dict) and item.get("type") == KINDS[artifact],
                f"{path}: invalid record type",
            )
            key = item.get("id")
            require(
                isinstance(key, str)
                and bool(re.fullmatch(PATTERNS["id"], key))
                and key not in records,
                f"{path}: invalid or duplicate record ID",
            )
            records[key] = item
    assert namespace is not None
    snapshot = Snapshot(namespace, groups, records)
    for item in records.values():
        _fields(item, item["type"], snapshot, item["id"], record=True)
    for item in groups["requirements"]:
        _ids(item["criteria"], item["id"])
    _backlog(snapshot)
    _execution(snapshot)
    _releases(snapshot)
    _changelog(snapshot)
    return snapshot
