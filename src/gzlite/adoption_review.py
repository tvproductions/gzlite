"""Read-only first-adoption and upgrade review for project maintainers."""

import argparse
import re
import subprocess
from pathlib import Path
from typing import Any

from gzlite.adoption_trace import trace
from gzlite.records import history, transactions
from gzlite.records.commands import checked_files
from gzlite.records.project import PROFILE, RecordsProject, open_project, read_optional
from gzlite.records.schema import exact, read_json, require, validate_text
from gzlite.records.transfer import _sources

_SECTION = re.compile(rb"(?m)^```gzlite-adoption\r?\n(.*?)^```[ \t]*\r?$", re.DOTALL)


def add_parser(parsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    """Keep adoption acceptance independent of Python and local view checks."""
    parser = parsers.add_parser("adoption", help="review project workflow evidence")
    check = parser.add_subparsers(dest="action", required=True).add_parser("check")
    check.add_argument("--project", type=Path, required=True)
    check.add_argument(
        "--review", type=Path, required=True, help="project-relative adoption record"
    )
    check.add_argument("--governing-ref", help="governing branch for archive verification")
    check.add_argument("--allowed-signers", type=Path, help="external maintainer trust file")


def local_path(value: str) -> Path:
    """Limit review inputs to ordinary files in this checkout."""
    validate_text(value, multiline=False, context="review path")
    path = Path(value)
    require(
        bool(path.parts)
        and not path.anchor
        and ".." not in path.parts
        and ".git" not in path.parts
        and not any(char in value for char in ":\\*?["),
        f"choose a project-relative evidence path for {value}",
    )
    return path


def read_review(raw: bytes) -> dict[str, Any]:
    """Locate one bounded section without taking ownership of surrounding prose."""
    sections = _SECTION.findall(raw)
    require(len(sections) == 1, "select one gzlite-adoption section in the adoption record")
    review = read_json(sections[0])
    exact(
        review,
        {"inventory", "requirement", "criterion", "outcome", "release", "decision"},
        "adoption review",
    )
    for field in ("requirement", "criterion", "outcome", "release"):
        validate_text(review[field], multiline=False, context=field)
    return review


def inventory(project: RecordsProject, review: dict[str, Any]) -> None:
    """Compare declared authorities and the reviewed dispositions before any transfer."""
    rows = review["inventory"]
    require(isinstance(rows, list) and bool(rows), "inventory existing sources and owners")
    seen: set[Path] = set()
    for row in rows:
        exact(row, {"owner", "source", "disposition"}, "inventory row")
        validate_text(row["owner"], multiline=False, context="source owner")
        path = local_path(row["source"])
        require(
            path not in seen and row["disposition"] in ("retain", "archive", "transfer"),
            f"{row['owner']}: reconcile conflicting ownership of {path} and repeat review",
        )
        seen.add(path)
        try:
            history.verify_tracked(project, [path])
        except ValueError as error:
            raise ValueError(
                f"{row['owner']}: reconcile {path} before transfer. {error}"
            ) from error


def verified_maintainer(project: RecordsProject, commit: str, signers: Path | None) -> str | None:
    """Use Git's verified SSH principal with a caller-owned maintainer list."""
    if signers is None:
        return None
    trusted = signers.resolve(strict=True)
    require(
        not trusted.is_relative_to(project.root) and trusted.is_file(),
        "choose the maintainer signers file outside the project",
    )
    header = project.git("cat-file", "commit", commit).stdout.partition(b"\n\n")[0]
    if b"\ngpgsig -----BEGIN SSH SIGNATURE-----" not in header:
        return None
    result = project.git(
        "-c",
        f"gpg.ssh.allowedSignersFile={trusted}",
        "-c",
        "gpg.ssh.program=ssh-keygen",
        "log",
        "-1",
        "--format=%G?%n%GS",
        commit,
        check=False,
    )
    verdict, _, principal = result.stdout.decode().strip().partition("\n")
    return principal if result.returncode == 0 and verdict == "G" and principal else None


def accepted(
    project: RecordsProject,
    path: Path,
    raw: bytes,
    review: dict[str, Any],
    signers: Path | None,
    head: str,
) -> bool:
    """Require a decision-only successor to the commit containing the reviewed inventory."""
    decision = review["decision"]
    if decision is None:
        return False
    exact(decision, {"status", "inventory_confirmed", "maintainer", "revision"}, "decision")
    require(decision["status"] == "accepted", "resolve the outstanding maintainer decision")
    require(decision["inventory_confirmed"] is True, "confirm the full source inventory")
    validate_text(decision["maintainer"], multiline=False, context="maintainer")
    parents = project.git("rev-list", "--parents", "-1", head).stdout.decode().split()
    require(
        len(parents) == 2 and decision["revision"] == parents[1],
        "repeat review for the current revision and record the decision in its own commit",
    )
    base = parents[1]
    changed = project.git("diff", "--name-only", "-z", base, head).stdout
    require(changed == path.as_posix().encode() + b"\0", "reviewed inputs changed since approval")
    before = project.git("cat-file", "blob", f"{base}:{path.as_posix()}").stdout
    require(
        read_review(before) == dict(review, decision=None)
        and _SECTION.sub(b"", before) == _SECTION.sub(b"", raw),
        "review inventory, scope or narrative changed since approval",
    )
    signer = verified_maintainer(project, head, signers)
    if signer is None:
        return False
    require(signer == decision["maintainer"], "reconcile the signer and named maintainer")
    print(f"Accepted by {signer} for {base}. Decision {head} in {path}")
    return True


def check(args: argparse.Namespace) -> int:
    """Follow one approved increment from the current records to its review."""
    try:
        project = open_project(args.project)
    except ValueError as error:
        if str(error) == "records requires the lite profile":
            raise ValueError(
                f"{PROFILE}: Heavy needs qualified, explicitly activated Backplane. "
                "Preserve current owners pending qualification"
            ) from error
        raise
    transactions.assert_no_pending(project)
    head = project.git("rev-parse", "--verify", "HEAD", check=False).stdout.decode().strip()
    path = local_path(args.review.as_posix())
    raw = read_optional(project.root / path)
    if raw is None:
        raise ValueError(f"restore {path}")
    history.verify_tracked(project, [PROFILE, path])
    review = read_review(raw)
    inventory(project, review)
    current, snapshot, observed = checked_files(project, args.governing_ref, tracked=True)
    for name in ("requirements", "backlog", "roadmap", "work", "releases"):
        require(bool(snapshot.groups[name]), f"populate {name} with governing project facts")
    inputs = {
        local_path(ref["locator"])
        for ref in _sources(list(snapshot.records.values()))
        if ref["availability"] == "available"
        and ref["revision"].startswith("sha256:")
        and not ref["locator"].startswith("https://")
    }
    history.verify_tracked(project, sorted(inputs))
    for fact in trace(project, snapshot, current, review, observed):
        print(fact)
    print(f"Review {head}. Confirm the complete source inventory and recovery proof.")
    for row in review["inventory"]:
        print(f"{row['source']} — {row['owner']} — {row['disposition']}")
    require(project.git("rev-parse", "HEAD").stdout.decode().strip() == head, "HEAD moved, retry")
    if accepted(project, path, raw, review, args.allowed_signers, head):
        return 0
    print("Ready for review — compare delivery, owners and approval with the reviewed scope.")
    return 2


def run(args: argparse.Namespace) -> int:
    """Leave all project authorities intact when the evidence is incomplete."""
    try:
        return check(args)
    except (ValueError, OSError, subprocess.SubprocessError, KeyError, TypeError) as error:
        print(f"Incomplete — project maintainer: {error}. Reconcile the source and retry.")
        return 1
