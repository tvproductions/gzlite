"""Checkout writer exclusion and durable private reviewed-update evidence."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import secrets
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any

from gzlite import cli
from gzlite import codex_recovery as private

if TYPE_CHECKING:
    from gzlite.freshen import FreshenPlan


@dataclass(frozen=True)
class Entry:
    directory: bool
    before: bytes | None = field(repr=False)
    before_mode: int | None
    after: bytes | None = field(repr=False)
    after_mode: int | None


@dataclass(frozen=True)
class Snapshot:
    root: Path
    update_id: str
    phase: str
    direction: str
    entries: dict[str, Entry]
    prepare_native: bool
    fingerprint: str
    record: str = "apply"


def location(root: Path) -> Path:
    return private.state_dir(root).parent / "gzlite-updates"


def _identity(root: Path, admin: Path) -> list[str | int]:
    admin = admin.resolve()
    info = admin.stat()
    return [str(root.resolve()), str(admin), info.st_dev, info.st_ino]


def _secure(path: Path, *, directory: bool = True) -> None:
    try:
        private._check(path, directory=directory)
        info = path.lstat()
        if os.name != "posix" or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise cli.AdoptionError("private update storage required")
    except (OSError, ValueError) as exc:
        raise cli.AdoptionError("missing or unsafe recovery evidence") from exc


def _encode(data: dict[str, Any]) -> bytes:
    return json.dumps(data, separators=(",", ":")).encode()


def _read(path: Path) -> dict[str, Any]:
    _secure(path, directory=False)
    try:
        envelope = json.loads(path.read_bytes())
        data = envelope["data"]
        if (
            not isinstance(data, dict)
            or hashlib.sha256(_encode(data)).hexdigest() != envelope["sha256"]
        ):
            raise ValueError
        return data
    except (ValueError, KeyError, TypeError) as exc:
        raise cli.AdoptionError("damaged recovery evidence") from exc


def sync_directory(directory: Path) -> None:
    """Reviewed writes require durable directory entries, even after a rename."""
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _write(path: Path, data: dict[str, Any]) -> None:
    if os.path.lexists(path):
        _secure(path, directory=False)
    payload = _encode({"data": data, "sha256": hashlib.sha256(_encode(data)).hexdigest()})
    with private._staged(path, payload, 0o600) as temp:
        os.replace(temp, path)
    sync_directory(path.parent)
    if _read(path) != data:
        raise cli.AdoptionError("failed to verify recovery evidence")


def _state(root: Path) -> dict[str, Any]:
    folder = location(root)
    if os.path.lexists(folder):
        _secure(folder)
        if os.path.lexists(folder / "state.json"):
            state = _read(folder / "state.json")
            if state.get("checkout") != _identity(root, folder.parent):
                raise cli.AdoptionError("wrong checkout for recovery")
            return state
        # Initial state precedes every update ID. A killed first write may
        # leave only private staging files. Never infer state from their bytes.
        for item in folder.iterdir():
            if not re.fullmatch(r"\.gzlite-[a-z0-9_]{8}\.tmp", item.name):
                raise cli.AdoptionError("missing update state alongside recovery evidence")
            _secure(item, directory=False)
    return {"checkout": _identity(root, folder.parent), "latest": None, "pending": None}


@contextmanager
def guard(root: Path, *, recovery: bool = False) -> Generator[None]:
    """Lock the Git admin directory itself. Closing the descriptor releases it."""
    if not os.path.lexists(root / ".git"):
        yield
        return
    if os.name != "posix":
        if os.path.lexists(location(root)):
            raise cli.AdoptionError("unsupported update storage")
        yield
        return
    import fcntl

    marker = private._git_marker(root)
    admin = location(root).parent
    fd = os.open(admin, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise cli.AdoptionError("checkout busy") from exc
        with private._use_locked_git_directory(root, admin, marker, fd):
            if _state(root)["pending"] and not recovery:
                raise cli.AdoptionError(
                    "update pending, inspect gzlite rollback --pending before writing"
                )
            yield
    finally:
        os.close(fd)


def _entries(plan: FreshenPlan) -> dict[str, Entry]:
    from gzlite.update_review import _observe

    observed = replace(plan, modes={})
    _observe(observed)
    if observed.modes != plan.modes:
        raise cli.AdoptionError("project modes changed after review")
    entries = {}
    for folder in cli._missing_parents(plan.root, plan.writes):
        name = folder.relative_to(plan.root).as_posix()
        entries[name] = Entry(True, None, None, None, 0o700)
    for name in [*plan.writes, *plan.deletes]:
        before = plan.before[name]
        mode = plan.modes[name]
        after = plan.writes[name].encode() if name in plan.writes else None
        after_mode = (0o600 if mode is None else mode) if after is not None else None
        entries[name] = Entry(False, before, mode, after, after_mode)
    for name in plan.directories:
        entries[name] = Entry(True, None, plan.modes[name], None, None)
    return entries


def _file(snapshot: Snapshot) -> Path:
    return location(snapshot.root) / snapshot.update_id / f"{snapshot.record}.json"


def _save(snapshot: Snapshot) -> None:
    data = asdict(snapshot)
    data["root"] = _identity(snapshot.root, location(snapshot.root).parent)
    for entry in data["entries"].values():
        for side in ("before", "after"):
            if entry[side] is not None:
                entry[side] = base64.b64encode(entry[side]).decode()
    path = _file(snapshot)
    if os.path.lexists(path):
        raise cli.AdoptionError("duplicate update evidence")
    _write(path, data)
    if _snapshot(snapshot.root, snapshot.update_id, snapshot.record) != snapshot:
        raise cli.AdoptionError("snapshot verification failed")


def _snapshot(root: Path, update_id: str, record: str) -> Snapshot:
    if not re.fullmatch("[a-f0-9]{32}", update_id) or not re.fullmatch(
        "apply|undo-[a-f0-9]{32}", record
    ):
        raise cli.AdoptionError("invalid update identity")
    folder = location(root) / update_id
    _secure(folder)
    data = _read(folder / f"{record}.json")
    if (
        data["root"] != _identity(root, folder.parent.parent)
        or data["update_id"] != update_id
        or data["record"] != record
    ):
        raise cli.AdoptionError("wrong checkout or update")
    data["root"] = root
    for name, entry in data["entries"].items():
        for side in ("before", "after"):
            if entry[side] is not None:
                entry[side] = base64.b64decode(entry[side], validate=True)
        data["entries"][name] = Entry(**entry)
    return Snapshot(**data)


def load(root: Path, update_id: str) -> Snapshot:
    state = _state(root)
    if state["pending"] == update_id:
        return replace(_snapshot(root, update_id, state["record"]), phase=state["phase"])
    if state["latest"] != update_id or state["pending"]:
        raise cli.AdoptionError("not the latest applicable update")
    return replace(_snapshot(root, update_id, "apply"), phase="completed")


def pending(root: Path) -> Snapshot:
    update_id = _state(root)["pending"]
    if not update_id:
        raise cli.AdoptionError("no pending update")
    return load(root, update_id)


def _start(snapshot: Snapshot, state: dict[str, Any]) -> Snapshot:
    if private.pending(snapshot.root):
        raise cli.AdoptionError("Codex recovery pending")
    _save(snapshot)
    state.update(pending=snapshot.update_id, phase=snapshot.phase, record=snapshot.record)
    _write(location(snapshot.root) / "state.json", state)
    return snapshot


def begin(plan: FreshenPlan) -> Snapshot:
    """Verify the full reviewed state, save both images, then mark pending."""
    root = plan.root
    state = _state(root)
    if not plan.fingerprint or state["pending"] or os.name != "posix":
        raise cli.AdoptionError("unreviewed, pending or unsupported update")
    entries = _entries(plan)
    folder = location(root)
    folder.mkdir(mode=0o700, exist_ok=True)
    _secure(folder)
    sync_directory(folder.parent)
    if not (folder / "state.json").exists():
        _write(folder / "state.json", state)
    update_id = secrets.token_hex(16)
    (folder / update_id).mkdir(mode=0o700)
    sync_directory(folder)
    return _start(
        Snapshot(
            root, update_id, "starting", "apply", entries, plan.prepare_native, plan.fingerprint
        ),
        state,
    )


def begin_undo(saved: Snapshot) -> Snapshot:
    """Caller verifies all updated images under guard before starting undo."""
    state = _state(saved.root)
    if state["pending"] or load(saved.root, saved.update_id) != saved:
        raise cli.AdoptionError("cannot undo this update")
    return _start(
        replace(saved, phase="starting", direction="undo", record="undo-" + secrets.token_hex(16)),
        state,
    )


def journal(saved: Snapshot, phase: str) -> None:
    state = _state(saved.root)
    if state["pending"] != saved.update_id or state["record"] != saved.record:
        raise cli.AdoptionError("wrong pending operation")
    state["phase"] = phase
    _write(location(saved.root) / "state.json", state)


def finish(saved: Snapshot, phase: str) -> None:
    """Commit acceptance or verified reversion as one atomic state change."""
    state = _state(saved.root)
    if phase not in ("completed", "aborted") or pending(saved.root) != replace(
        saved, phase=state["phase"]
    ):
        raise cli.AdoptionError("wrong pending operation")
    if phase == "completed":
        state["latest"] = saved.update_id if saved.direction == "apply" else None
    state.update(pending=None, phase=phase)
    _write(location(saved.root) / "state.json", state)
