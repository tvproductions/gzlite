"""Command line entry points for project-owned lite records."""

import argparse
import difflib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from gzlite.records import continuation, history, plans, transactions
from gzlite.records.project import SIDECARS, VIEWS, RecordsProject, open_project
from gzlite.records.schema import Snapshot, parse_sidecars, require
from gzlite.records.views import render_views, sha


def add_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    """Register the installed records command group."""
    parser = subparsers.add_parser("records", help="preview, check and manage lite project records")
    actions = parser.add_subparsers(dest="records_action", required=True)
    init = actions.add_parser("init", help="preview the twelve paths or apply a reviewed plan")
    for label in ("namespace", "expect-sha256"):
        init.add_argument(f"--{label}")
    for label in ("seed", "transfer", "plan", "apply", "inspect-dir"):
        init.add_argument(f"--{label}", type=Path)
    check = actions.add_parser("check", help="verify local records and generated views")
    check.add_argument("--require-tracked", action="store_true")
    render = actions.add_parser("render", help="preview or replace current generated views")
    render.add_argument("--apply", action="store_true")
    recover = actions.add_parser("recover", help="inspect or recover an interrupted write")
    recover.add_argument("--apply", action="store_true")
    recover.add_argument("--expect-sha256")
    resume = actions.add_parser("resume", help="inspect the selected lite continuation")
    handoff = actions.add_parser("handoff", help="save to the inspected lite continuation")
    handoff.add_argument("--expect-target", required=True)
    handoff.add_argument("--expect-revision", required=True)
    handoff.add_argument("--message-file", type=Path, required=True)
    for action in (check, render, resume, handoff):
        action.add_argument(
            "--governing-ref", help="exact branch or remote-tracking ref for historical proof"
        )
    for action in (init, check, render, recover, resume, handoff):
        action.add_argument("--project", type=Path, required=True)


def _preview_files(plan: plans.InitPlan) -> None:
    for name in plan.candidate:
        current, proposed = plan.starting[name], plan.candidate[name]
        if current == proposed:
            continue
        print(f"{'CREATE' if current is None else 'UPDATE'}  {name.as_posix()}")
        if current is not None:
            for line in difflib.unified_diff(
                current.decode("utf-8").splitlines(),
                proposed.decode("utf-8").splitlines(),
                fromfile=f"current/{name.as_posix()}",
                tofile=f"candidate/{name.as_posix()}",
                lineterm="",
            ):
                print(line)


def _preview(plan: plans.InitPlan) -> None:
    """Show the reviewed path and authority differences."""
    _preview_files(plan)
    if plan.transfer is None:
        return
    for item in plan.transfer["mappings"]:
        print(
            f"MAP     {item['source']['locator']}: {', '.join(item['source_fields'])} -> {item['destination']['id']}"
        )
    if plan.archive is not None:
        archive, digest = plan.archive
        print(f"KEEP    {archive['locator']} at {archive['revision']} (sha256:{digest})")
        for mapping in plan.transfer["changelog"]["entries"]:
            destination = mapping["destination"]["id"]
            version = "Unreleased" if mapping["release"] is None else mapping["release"]["id"]
            print(f"MAP     {mapping['entry']['record_id']} -> {destination} -> {version}")


def _init(project: RecordsProject, args: argparse.Namespace) -> int:
    """Preview an isolated candidate or apply the exact approved plan."""
    if args.apply is not None:
        require(
            bool(args.expect_sha256)
            and all(
                getattr(args, key) is None
                for key in (
                    "namespace",
                    "seed",
                    "transfer",
                    "plan",
                    "inspect_dir",
                )
            ),
            "init apply requires only --apply PLAN and --expect-sha256 DIGEST",
        )
        plan = plans.recheck_plan(project, args.apply, args.expect_sha256)
        changed = transactions.apply(project, transactions.from_init_plan(plan))
        if changed:
            print(f"APPLIED {len(changed)} paths")
            print("PENDING Git verification and any remaining authority dispositions")
        else:
            print("NO CHANGES")
        return 0
    require(args.plan is not None and args.expect_sha256 is None, "init preview requires --plan")
    plan = plans.build_plan(project, args.namespace, args.seed, args.transfer)
    if plan is None:
        print("NO CHANGES")
        return 0
    digest = plans.write_preview(plan, args.plan, args.inspect_dir)
    _preview(plan)
    if args.inspect_dir is not None:
        print(f"REVIEW  {args.inspect_dir}")
    print(f"PLAN    sha256:{digest}")
    print("PENDING records apply and Git verification")
    return 0


def _complete(
    project: RecordsProject, governing_ref: str | None
) -> tuple[dict[Path, bytes], dict[Path, bytes], Snapshot, dict[str, bytes]]:
    """Resolve the validated live snapshot and its regenerated Markdown candidate."""
    contents = project.read_files()
    missing = [path.as_posix() for path, raw in contents.items() if raw is None]
    require(not missing, f"PENDING incomplete records: {', '.join(missing)}")
    live = {path: raw for path, raw in contents.items() if raw is not None}
    snapshot = parse_sidecars({path: live[path] for path in SIDECARS.values()})
    history.verify_cutover(project, snapshot, governing_ref)
    observed = history.verify_sources(project, snapshot)
    for name in VIEWS.values():
        require(b"<!-- gzlite:records:" in live[name], f"PENDING missing generated region {name}")
    return live, {**live, **render_views(snapshot, live)}, snapshot, observed


def checked_files(
    project: RecordsProject, governing_ref: str | None, *, tracked: bool
) -> tuple[dict[Path, bytes], Snapshot, dict[str, bytes]]:
    """Return current files only after checking views and requested Git evidence."""
    current, candidate, snapshot, observed = _complete(project, governing_ref)
    stale = [path for path in VIEWS.values() if current[path] != candidate[path]]
    require(not stale, "\n".join(f"STALE VIEW {path.as_posix()}" for path in stale))
    if tracked:
        history.verify_tracked(project)
    return current, snapshot, observed


def _check_or_render(project: RecordsProject, args: argparse.Namespace) -> int:
    profile_sha256 = sha(project.profile())
    if args.records_action == "check":
        checked_files(project, args.governing_ref, tracked=args.require_tracked)
        tracked = ", 12 tracked paths" if args.require_tracked else ""
        print(f"VALID records and current views{tracked}")
        return 0
    current, candidate, _, _ = _complete(project, args.governing_ref)
    if current == candidate:
        print("NO CHANGES")
    elif args.apply:
        change = transactions.from_render(current, candidate, profile_sha256)
        applied = transactions.apply(project, change)
        unit = "path" if len(applied) == 1 else "paths"
        print(f"APPLIED {len(applied)} {unit}")
    else:
        for path in VIEWS.values():
            if current[path] != candidate[path]:
                print(f"UPDATE  {path.as_posix()} generated region")
    return 0


def _recover(project: RecordsProject, args: argparse.Namespace) -> int:
    """Expose the recovery digest separately from the apply action."""
    require(
        args.apply == bool(args.expect_sha256), "recover apply requires --apply and --expect-sha256"
    )
    if args.apply:
        report = transactions.recover(project, args.expect_sha256)
        print(f"RECOVERED {report.action}")
    else:
        report = transactions.inspect_recovery(project)
        if report.action == "none":
            print("NO PENDING TRANSACTION")
        else:
            print(f"RECOVERY {report.action}")
            print(f"PLAN    sha256:{report.digest}")
    return 0


def _continuation(project: RecordsProject, args: argparse.Namespace) -> int:
    """Inspect or save the selected continuation under the records guard."""
    profile_sha256 = sha(project.profile())
    current, rendered, _, _ = _complete(project, args.governing_ref)
    require(current[continuation.WORK] == rendered[continuation.WORK], "STALE VIEW WORK.md")
    selected = continuation.resolve(current)
    git = continuation.git_state(project)
    if args.records_action == "handoff":
        require(
            (args.expect_target, args.expect_revision) == (selected.target, selected.revision),
            "STALE continuation target or revision",
        )
        message = args.message_file.read_text(encoding="utf-8")
        candidate = continuation.candidate_files(current, selected, message, git)
        updated = continuation.resolve(candidate)
        transactions.apply(
            project,
            transactions.ChangeSet(
                "continuation", updated.revision, dict(current), candidate, profile_sha256
            ),
        )
        current, rendered, _, _ = _complete(project, args.governing_ref)
        require(current[continuation.WORK] == rendered[continuation.WORK], "STALE VIEW WORK.md")
        selected = continuation.resolve(current)
        require(selected == updated, "continuation changed during save readback")
        git = continuation.git_state(project)
    print(json.dumps(selected.report(git), indent=2))
    return 0


def run(args: Any) -> int:
    """Run one consistent operation under the owning checkout guard."""
    try:
        project = open_project(args.project)
        with transactions.guard(project):
            if args.records_action == "recover":
                return _recover(project, args)
            transactions.assert_no_pending(project)
            if args.records_action == "init":
                return _init(project, args)
            if args.records_action in ("resume", "handoff"):
                return _continuation(project, args)
            return _check_or_render(project, args)
    except (ValueError, OSError, subprocess.SubprocessError, KeyError, TypeError) as error:
        print(f"records blocked: {error}", file=sys.stderr)
        return 1
