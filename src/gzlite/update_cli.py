"""CLI boundary for private candidate review and checkout-bound recovery."""

import argparse
import subprocess
from collections.abc import Callable, Generator
from contextlib import contextmanager, nullcontext
from pathlib import Path
from typing import Any

from gzlite import cli, codex_candidate, codex_recovery, drift, update_store, update_transaction
from gzlite.codex_activation import EFFECTIVE, SOURCE
from gzlite.freshen import FreshenPlan
from gzlite.paths import BUNDLE_LOCK
from gzlite.update_review import export_candidate, review_candidate


def _report(native: bool, applied: bool) -> dict[str, Any]:
    readiness = "verified" if native and applied else "unverified"
    return {
        "prepare_native": "codex" if native else None,
        "configuration": "verified" if applied else "preview",
        "installation": {"codex": readiness, "other_hosts": "unverified"},
        "discovery": {"codex": readiness, "other_hosts": "unverified"},
        "activation": "separate, unchanged",
    }


def _match(expected: object, supplied: str | None) -> None:
    if not supplied or expected != supplied:
        raise cli.AdoptionError("fingerprint mismatch, review again before applying")


def _noop() -> None:
    pass


@contextmanager
def _checks(
    root: Path,
    native: bool,
    destination: bytes | None,
    lock: bytes | None,
    original: bytes | None,
    original_lock: bytes | None,
) -> Generator[tuple[Callable[[], None], Callable[[], None]]]:
    if codex_recovery.pending(root):
        raise cli.AdoptionError("Codex recovery pending")
    if not native:
        yield _noop, _noop
        return
    if not destination or not original or not original_lock or not lock:
        raise cli.AdoptionError("missing reviewed Codex binding")
    try:
        codex_candidate.validated_release(root, original, original_lock)
    except cli.AdoptionError:
        raise cli.AdoptionError(
            "verify the original Codex selection, release and lock before switching"
        ) from None

    def revert() -> None:
        with codex_candidate.prepared(
            root, original, verify_only=True, adopter_lock=original_lock
        ) as verify:
            verify()

    with codex_candidate.prepared(root, destination, adopter_lock=lock) as verify:
        yield verify, revert


def _status(root: Path) -> dict[str, Any]:
    try:
        report = cli.status(root)
        return {key: report[key] for key in ("status", "pending_files") if key in report}
    except cli.AdoptionError, OSError, ValueError, KeyError, subprocess.SubprocessError:
        return {"status": "unavailable"}


def _freshen(root: Path, args: argparse.Namespace) -> dict[str, Any]:
    native = bool(args.prepare_native)
    ref = args.starter_ref or cli.source_revision()
    if args.candidate:
        if args.apply or native:
            raise cli.AdoptionError("--candidate only exports files")
        return export_candidate(root, ref, args.candidate)

    def review() -> FreshenPlan:
        return review_candidate(root, ref, args.review, prepare_native=native)

    plan = review()
    binding = drift._codex_binding(plan)
    required = bool(binding and binding.changes_discovery and SOURCE not in plan.before)
    if native and not required:
        raise cli.AdoptionError("no tracked Codex binding switch, keep codex-activation separate")
    result = {
        "status": plan.status,
        "from_version": plan.from_version,
        "from_revision": plan.from_revision,
        "to_version": plan.to_version,
        "hosts": plan.hosts,
        "writes": sorted(plan.writes),
        "deletes": plan.deletes,
        "directories": plan.directories,
        "fingerprint": plan.fingerprint,
        **_report(native, False),
        "retained_fragment": plan.retained_fragment,
        "requires_native": "codex" if required else None,
    }
    if not args.apply:
        return result
    _match(plan.fingerprint, args.fingerprint)
    if required and not native:
        raise cli.AdoptionError("review and apply with --prepare-native codex")
    if plan.status == "current":
        return result
    with _checks(
        root,
        native,
        plan.writes.get(EFFECTIVE, "").encode(),
        plan.writes.get(BUNDLE_LOCK, "").encode() or plan.before.get(BUNDLE_LOCK),
        plan.before.get(EFFECTIVE),
        plan.before.get(BUNDLE_LOCK),
    ) as (verify, revert):
        if native:
            plan = review()
            _match(plan.fingerprint, args.fingerprint)
        update_id = update_transaction.execute(plan, verify, verify_reversion=revert)
    return {
        **result,
        **_report(native, True),
        "status": "freshened",
        "update_id": update_id,
        "recovery": str(update_store.location(root) / update_id),
        "post_apply_status": _status(root),
    }


def _rollback(root: Path, args: argparse.Namespace) -> dict[str, Any]:
    def restore(
        fingerprint: str | None = None,
        verify: Callable[[], None] = _noop,
        revert: Callable[[], None] = _noop,
    ) -> dict[str, object]:
        return update_transaction.restore(
            root,
            args.update,
            pending=args.pending,
            fingerprint=fingerprint,
            verify=verify,
            verify_reversion=revert,
        )

    preview = restore()
    saved = update_store.pending(root) if args.pending else update_store.load(root, args.update)
    native = saved.prepare_native
    if args.prepare_native and not native:
        raise cli.AdoptionError("this operation has no native preparation")
    if not args.apply:
        return {**preview, **_report(native, False)}
    _match(preview["fingerprint"], args.fingerprint)
    if native and not args.prepare_native:
        raise cli.AdoptionError("rollback requires --prepare-native codex")

    def images(path: str) -> tuple[bytes | None, bytes | None]:
        entry = saved.entries.get(path)
        if not entry:
            return None, None
        if args.pending and saved.direction == "undo":
            return entry.after, entry.before
        return entry.before, entry.after

    destination, original = images(EFFECTIVE)
    lock, original_lock = images(BUNDLE_LOCK)
    with _checks(root, native, destination, lock, original, original_lock) as (verify, revert):
        result = restore(args.fingerprint, verify, revert)
    return {**result, **_report(native, True)}


def run(args: argparse.Namespace) -> dict[str, Any]:
    root = cli._adoption_root(args.project)
    if not args.apply and args.fingerprint is not None:
        raise cli.AdoptionError("--fingerprint requires --apply")
    if args.apply and not args.fingerprint:
        raise cli.AdoptionError("--apply requires a nonempty --fingerprint")
    recovery = args.command == "rollback" and args.pending
    with update_store.guard(root, recovery=recovery) if args.apply else nullcontext():
        if args.command == "rollback":
            return _rollback(root, args)
        return _freshen(root, args)
