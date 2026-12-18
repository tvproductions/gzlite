"""Coordinate reviewed Codex activation and one-time checkout conversion."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from gzlite import codex_activation as activation
from gzlite import codex_candidate as candidate
from gzlite import codex_recovery as recovery
from gzlite.gitenv import clean_git_env
from gzlite.releases import SHA


def _git(root: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "--no-optional-locks", "--no-replace-objects", *args],
        cwd=root,
        env={**clean_git_env(), "GIT_NO_LAZY_FETCH": "1"},
        capture_output=True,
        check=True,
        timeout=20,
    ).stdout


def _prior(root: Path, commit: str) -> bytes:
    """Only recover an explicit, ancestral, ordinary tracked file."""
    if not SHA.fullmatch(commit):
        raise ValueError("use the full prior commit SHA")
    _git(root, "merge-base", "--is-ancestor", commit, "HEAD")
    entry = _git(root, "ls-tree", commit, "--", activation.EFFECTIVE)
    if not entry.startswith((b"100644 blob ", b"100755 blob ")):
        raise ValueError("prior commit lacks a regular tracked Codex configuration")
    return _git(root, "show", f"{commit}:{activation.EFFECTIVE}")


def _conversion(view: activation.Checkout, args: argparse.Namespace) -> bytes:
    if args.save_prior:
        if view.source is not None or view.local is None or not view.head:
            raise ValueError("save the tracked configuration before conversion")
        prior = _prior(view.root, view.head)
        if view.local != prior or _git(view.root, "show", f":{activation.EFFECTIVE}") != prior:
            raise ValueError("preserve and review edited configuration before saving")
        return prior
    if view.source is None or view.local is not None:
        raise ValueError("restore only an absent local configuration after conversion")
    if not SHA.fullmatch(args.recover_from):
        raise ValueError("use the full prior commit SHA")
    saved = recovery.read_optional(recovery.state_dir(view.root) / "prior.json")
    if saved is None:
        return candidate.bootstrap(_prior(view.root, args.recover_from))
    record = json.loads(saved)
    if not isinstance(record, dict):
        raise ValueError("invalid private Codex backup")
    config = record.get("config")
    if not isinstance(config, str):
        raise ValueError("invalid private Codex backup")
    content = config.encode()
    if record.get("commit") != args.recover_from or record.get("digest") != _digest(
        args.recover_from, content
    ):
        raise ValueError("prior backup disagrees with the requested commit")
    return content


def _digest(commit: str, content: bytes) -> str:
    return hashlib.sha256(commit.encode() + content).hexdigest()


def _review(view: activation.Checkout, args: argparse.Namespace) -> tuple[str, bytes | None]:
    if not (args.save_prior or args.recover_from is not None):
        return view.fingerprint, None
    data = _conversion(view, args)
    action = args.recover_from or "save-prior"
    return hashlib.sha256((view.fingerprint + action).encode() + data).hexdigest(), data


def _replacement(view: activation.Checkout, prior: bytes | None) -> tuple[bytes, bytes, bool]:
    if prior is not None:
        return prior, prior, False
    if view.source is None:
        raise ValueError("convert the tracked project selection before applying")
    if view.local is None:
        content = candidate.bootstrap(view.source)
    elif view.base is None and view.local != view.source:
        raise ValueError("no verified base for existing local edits, reconcile separately")
    else:
        content = candidate.candidate(view.base or view.source, view.local, view.source)
    scoped = candidate.suppress_duplicates(content, view.profile)
    return view.source, scoped, scoped != content


def _apply(root: Path, args: argparse.Namespace) -> dict[str, object]:
    def checked() -> tuple[activation.Checkout, bytes | None]:
        view = activation.inspect_checkout(root, recovery_mode=args.recover_from is not None)
        fingerprint, prior = _review(view, args)
        if fingerprint != args.fingerprint:
            raise ValueError("stale activation fingerprint, review again")
        if view.trusted is not True:
            raise ValueError("Codex project trust unverified")
        return view, prior

    def recheck() -> None:
        checked()

    checked()
    with recovery.apply_lock(root) as directory:
        view, prior = checked()
        desired, content, _ = _replacement(view, prior)
        with candidate.prepared(
            root, content, verify_only=args.save_prior, adopter_lock=view.adopter_lock
        ) as verify:
            if args.save_prior:
                verify()
                recheck()
                backup = json.dumps(
                    {
                        "commit": view.head,
                        "config": content.decode(),
                        "digest": _digest(view.head, content),
                    }
                ).encode()
                saved = directory / "prior.json"
                if recovery.read_optional(saved) not in (None, backup):
                    raise ValueError("preserve existing prior backup before replacing it")
                recovery.write_private(saved, backup)
                return {"status": "saved", "commit": view.head}

            def confirm() -> None:
                verify()
                final = activation.inspect_checkout(
                    root, recovery_mode=args.recover_from is not None
                )
                if final.profile_digest != view.profile_digest:
                    raise ValueError("Codex user configuration changed during verification")
                if final.adopter_lock != view.adopter_lock:
                    raise ValueError("adopter lock changed during verification")

            recovery.replace_verified(root, content, confirm, recheck=recheck, source=desired)
    return {
        "status": "restored" if prior is not None else "verified",
        "desired_current": desired == view.source,
    }


def _preview_duplicates(report: dict[str, object], view: activation.Checkout) -> None:
    from gzlite.cli import AdoptionError

    try:
        _, _, suppress = _replacement(view, None)
    except (AdoptionError, ValueError) as error:
        report["conflict"] = str(error)
        return
    if suppress:
        changes = report["changes"]
        if isinstance(changes, list):
            report["changes"] = [*changes, "suppress inherited duplicates"]
        if report["status"] == "current":
            report["status"] = "stale"


def _preview(root: Path, args: argparse.Namespace) -> dict[str, object]:
    """Inspect drift and optionally save the reviewed prior binding."""
    report = activation.preview(root)
    if not args.save_prior and report["mode"] != "converted":
        return report
    view = activation.inspect_checkout(root)
    if report["fingerprint"] != view.fingerprint:
        raise ValueError("checkout changed during preview")
    fingerprint, prior = _review(view, args)
    if prior is None:
        _preview_duplicates(report, view)
        return report
    binding = activation.binding(root, prior)
    if binding is None:
        raise ValueError("missing prior Codex marketplace")
    report.update(fingerprint=fingerprint, prior=binding.report(), prior_commit=view.head)
    return report


def _restore_preview(root: Path, args: argparse.Namespace) -> dict[str, object]:
    view = activation.inspect_checkout(root, recovery_mode=True)
    fingerprint, prior = _review(view, args)
    binding = activation.binding(root, prior or b"")
    if binding is None:
        raise ValueError("missing prior Codex marketplace")
    return {
        "status": "restore-preview",
        "prior": binding.report(),
        "prior_commit": args.recover_from,
        "fingerprint": fingerprint,
    }


def run(args: argparse.Namespace) -> dict[str, object]:
    """Never infer activation permission from a status or recovery request."""
    root = args.project.resolve(strict=True)
    from contextlib import nullcontext

    from gzlite.update_store import guard

    with guard(root) if args.apply else nullcontext():
        if sum((args.save_prior, args.recover_from is not None, args.recover)) > 1:
            raise ValueError("select one activation operation")
        if args.recover:
            if not args.apply or args.prepare_native or args.fingerprint:
                raise ValueError("use --recover --apply alone for an interrupted transaction")
            return {"status": recovery.recover(root)}
        if args.apply:
            if not args.fingerprint or args.prepare_native != "codex":
                raise ValueError("apply requires --fingerprint HASH --prepare-native codex")
            return _apply(root, args)
        if args.fingerprint or args.prepare_native:
            raise ValueError("fingerprint and native preparation require --apply")
        if args.recover_from is not None:
            return _restore_preview(root, args)
        return _preview(root, args)
