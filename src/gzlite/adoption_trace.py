"""Follow a Lite criterion through the reviewed scope and published claims."""

import re
from pathlib import Path
from typing import Any

from gzlite.records import continuation
from gzlite.records.project import MANAGED, RecordsProject
from gzlite.records.schema import Snapshot, require
from gzlite.records.transfer import source_key

type Row = dict[str, Any]


def ids(rows: list[Row]) -> set[str]:
    """Collect the typed references already resolved by the records schema."""
    return {row["id"] for row in rows}


def pinned(sources: list[Row], context: str) -> list[str]:
    """Show only evidence the records reader could retrieve."""
    require(
        bool(sources) and all(row["availability"] == "available" for row in sources),
        f"{context}: supply available, pinned evidence",
    )
    return [f"{row['locator']} @ {row['revision']}" for row in sources]


def _criterion_in_table(text: str, criterion: str, statement: str) -> bool:
    """Match the ID and full wording in the first two cells of one Markdown row."""
    for line in text.splitlines():
        cells = line.strip().removeprefix("|").split("|", 2)
        if (
            len(cells) == 3
            and cells[0].strip() == criterion
            and " ".join(cells[1].split()) == statement
        ):
            return True
    return False


def selection(snapshot: Snapshot, review: Row, observed: dict[str, bytes]) -> str:
    """Connect the separate governing text to an actual outcome and milestone."""
    key, criterion, outcome = review["requirement"], review["criterion"], review["outcome"]
    requirement = snapshot.records.get(key, {})
    require(requirement.get("type") == "requirement", f"restore requirement {key}")
    authority = requirement["authority"]
    require(
        Path(authority["locator"]) not in MANAGED,
        f"{key}: link the separate next-major PRD",
    )
    proof = pinned([authority, *requirement["approvals"]], key)
    require(bool(requirement["approvals"]), f"{key}: supply PRD edition approval")
    item = snapshot.records.get(outcome, {})
    require(
        item.get("kind") == "outcome"
        and item["state"] != "not-planned"
        and any(
            link["requirement"]["id"] == key and link["criterion_id"] == criterion
            for link in item["coverage"]
        ),
        f"{outcome}: reconcile criterion {key}/{criterion} with the accepted PRD",
    )
    milestones = [
        row["id"] for row in snapshot.groups["roadmap"] if outcome in ids(row["outcomes"])
    ]
    require(bool(milestones), f"{outcome}: restore roadmap membership")
    text = observed[source_key(authority)].decode("utf-8")
    statement = next(row["statement"] for row in requirement["criteria"] if row["id"] == criterion)
    words = " ".join(text.split())
    normalized = " ".join(statement.split())
    expected = re.escape(normalized)
    pattern = rf"(?<![\w-]){re.escape(criterion)}(?![\w-])[ .:—*]*{expected}(?![\w-])"
    require(
        re.search(pattern, words) is not None or _criterion_in_table(text, criterion, normalized),
        f"{key}: reconcile criterion {criterion} and its wording with the pinned source",
    )
    return f"{key}/{criterion} {statement} → {outcome} → {milestones}. Review source and approval {proof}"


def execution(snapshot: Snapshot, current: dict[Path, bytes], outcome: str) -> str:
    """Surface the continuation alongside the selected execution and its proof."""
    note = continuation.resolve(current)
    require(
        bool(note.narrative and note.narrative.strip()),
        f"WORK.md: record next action for {note.target}",
    )
    row = next((row for row in snapshot.groups["work"] if row["outcome"]["id"] == outcome), None)
    require(row is not None, f"{outcome}: supply execution in WORK.md")
    assert row is not None
    require(
        not note.target.startswith("execution:") or note.target == f"execution:{row['id']}",
        f"WORK.md: resume {row['id']} or reconcile the selected outcome",
    )
    proof = pinned(row["evidence"], row["id"])
    return (
        f"{row['id']} approved via {row['approval']['locator']}, evidence {proof}. "
        f"Resume {note.target} — {note.narrative}"
    )


def publication(project: RecordsProject, snapshot: Snapshot, release: Row) -> str:
    """Compare the actual tag and landed evidence with each current shipment claim."""
    published = release["publication"]
    tag = f"v{release['version']}"
    result = project.git("rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}", check=False)
    commit = result.stdout.decode().strip()
    require(
        result.returncode == 0 and published["tag"]["revision"] == f"git-commit:{commit}",
        f"{tag}: restore the exact publication revision or correct the tag evidence",
    )
    members = ids(release["members"])
    entries = [
        row
        for row in snapshot.groups["changelog"]
        if row["release"] and row["release"]["id"] == release["id"]
    ]
    linked: set[str] = set()
    for row in entries:
        work = ids(row["work"])
        require(
            bool(work) and work <= members,
            f"{row['id']}: reconcile work {sorted(work - members)} against {tag}",
        )
        pinned(row["evidence"], row["id"])
        landed = [
            ref["revision"].split(":")[1]
            for ref in row["evidence"]
            if ref["revision"].startswith("git-commit:")
        ]
        require(
            bool(landed)
            and all(
                project.git("merge-base", "--is-ancestor", sha, commit, check=False).returncode == 0
                for sha in landed
            ),
            f"{row['id']}: trace landed changes to {tag}",
        )
        linked.update(work)
    require(
        members == linked, f"{tag}: reconcile changelog coverage for {sorted(members - linked)}"
    )
    return f"{tag} at {commit}, approval {published['approval']['locator']}, entries {sorted(ids(entries))}"


def trace(
    project: RecordsProject,
    snapshot: Snapshot,
    current: dict[Path, bytes],
    review: Row,
    observed: dict[str, bytes],
) -> list[str]:
    """Report scope independently from merged work still awaiting a decision."""
    outcome = review["outcome"]
    facts = [selection(snapshot, review, observed), execution(snapshot, current, outcome)]
    releases = snapshot.groups["releases"]
    chosen = snapshot.records.get(review["release"], {})
    require(
        chosen.get("type") == "release"
        and chosen.get("state") in ("selected", "published")
        and chosen.get("history") is None
        and outcome in ids(chosen["members"]),
        f"{outcome}: resolve approved scope in {review['release']}",
    )
    claimed: set[str] = set()
    for release in releases:
        if release["state"] == "withdrawn":
            continue
        claimed.update(ids(release["members"]))
        if release["state"] == "published" and release["history"] is None:
            facts.append(publication(project, snapshot, release))
    gates = chosen["gates"]
    require(
        bool(gates) and all(gate["verdict"] == "SATISFIED" for gate in gates),
        f"{chosen['id']}: reconcile missing or disputed gate evidence for the reviewed scope",
    )
    for gate in gates:
        evaluation = pinned([*gate["inputs"], gate["evaluation"]], gate["id"])
        facts.append(f"{gate['id']} {gate['statement']} — {gate['verdict']} {evaluation}")
    require(
        chosen["baseline"] is not None
        or not any(row["state"] == "published" and row != chosen for row in releases),
        f"{chosen['id']}: identify the published baseline",
    )
    baseline = chosen["baseline"]["id"] if chosen["baseline"] else "first release"
    facts.append(
        f"{baseline} → {chosen['version']} ({chosen['state']}, {chosen['impact']}) "
        f"{chosen['rationale']}. Members {sorted(ids(chosen['members']))}"
    )
    pending = {
        item["id"]
        for item in snapshot.groups["backlog"]
        if item["kind"] == "outcome" and item["state"] != "not-planned"
    } - claimed
    facts.append(f"Outside release scope {sorted(pending)}")
    return facts
