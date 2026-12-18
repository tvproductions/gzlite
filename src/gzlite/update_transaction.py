"""Reversible reviewed writes. Callers hold the checkout guard throughout."""

from __future__ import annotations

import hashlib
import json
import os
import stat
import tempfile
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

from gzlite import cli, codex_recovery
from gzlite import update_store as store

if TYPE_CHECKING:
    from collections.abc import Callable, Generator

    from gzlite.freshen import FreshenPlan

type Image = tuple[bytes | None, int | None]
type Tree = dict[str, Image]


def _target(saved: store.Snapshot, updated: bool) -> Tree:
    return {
        name: (entry.after, entry.after_mode) if updated else (entry.before, entry.before_mode)
        for name, entry in saved.entries.items()
    }


def _read(saved: store.Snapshot, name: str) -> Image:
    path = saved.root / name
    directory = saved.entries[name].directory
    try:
        for parent in reversed(path.relative_to(saved.root).parents):
            codex_recovery._check(saved.root / parent, directory=True)
        codex_recovery._check(path, directory=directory)
        try:
            mode = stat.S_IMODE(path.lstat().st_mode)
        except FileNotFoundError:
            return None, None
        return None if directory else path.read_bytes(), mode
    except ValueError as exc:
        raise cli.AdoptionError(f"unsafe update path {name}") from exc


def _inspect(saved: store.Snapshot, expected: Tree | None = None) -> Tree:
    before, after = _target(saved, False), _target(saved, True)
    current = {}
    for name in saved.entries:
        image = _read(saved, name)
        allowed = (before[name], after[name]) if expected is None else (expected[name],)
        if image not in allowed:
            raise cli.AdoptionError(f"changed update path {name}")
        current[name] = image
    return current


def _destination(saved: store.Snapshot, updated: bool, current: Tree) -> Tree:
    goal = _target(saved, updated)
    if not updated:
        # An unrelated child keeps its directory and all ancestors alive.
        for name in reversed(goal):
            if (
                saved.entries[name].directory
                and goal[name][1] is None
                and current[name][1] is not None
            ):
                children = (saved.root / name).iterdir()
                if any(
                    goal.get(child.relative_to(saved.root).as_posix()) != (None, None)
                    for child in children
                ):
                    goal[name] = current[name]
    return goal


@contextmanager
def _stage(folder: Path, data: bytes | None, mode: int) -> Generator[Path]:
    if data is not None:
        with codex_recovery._staged(folder / "stage", data, mode) as temp:
            yield temp
        return
    # Set the exact mode before exposing the directory to recovery. mkdir
    # alone would leave an unknown intermediate state under a strict umask.
    temp = Path(tempfile.mkdtemp(dir=folder))
    temp.chmod(mode)
    store.sync_directory(temp)
    yield temp


def _change(saved: store.Snapshot, name: str, current: Tree, goal: Image) -> None:
    path = saved.root / name
    data, mode = goal
    if mode is not None:
        # Stage inside the private update directory. Even a process death
        # between creation and fsync leaves no stageable project files.
        folder = store.location(saved.root) / saved.update_id
        store.journal(saved, f"stage {name}")
        with _stage(folder, data, mode) as temp:
            store.sync_directory(folder)
            store.journal(saved, f"replace {name} {temp.name}")
            codex_recovery._check(temp, directory=data is None)
            changed = any(temp.iterdir()) if data is None else temp.read_bytes() != data
            if changed or stat.S_IMODE(temp.lstat().st_mode) != mode:
                raise cli.AdoptionError("update staging changed")
            _inspect(saved, current)
            if _read(saved, name) != current[name]:
                raise cli.AdoptionError(f"changed update path {name}")
            os.replace(temp, path)
            store.sync_directory(folder)
    else:
        store.journal(saved, f"change {name}")
        _inspect(saved, current)
        if saved.entries[name].directory:
            path.rmdir()
        else:
            path.unlink()
    store.sync_directory(path.parent)
    current[name] = goal
    if _read(saved, name) != goal:
        raise cli.AdoptionError(f"failed to write {name}")
    store.journal(saved, f"done {name}")


def _move(saved: store.Snapshot, current: Tree, updated: bool, verify: Callable[[], None]) -> None:
    _inspect(saved, current)
    goal = _destination(saved, updated, current)
    for name in list(goal) if updated else reversed(goal):
        if current[name] != goal[name]:
            _change(saved, name, current, goal[name])
    _inspect(saved, goal)
    store.journal(saved, "verifying")
    verify()
    _inspect(saved, goal)


def _run(
    saved: store.Snapshot,
    verify: Callable[[], None],
    revert: Callable[[], None] | None,
    *,
    watched: store.Snapshot | None = None,
) -> None:
    updated = saved.direction == "apply"
    try:
        _move(watched or saved, _target(watched or saved, not updated), updated, verify)
    except Exception:
        try:
            _move(saved, _inspect(saved), not updated, revert or (lambda: None))
            store.finish(saved, "aborted")
        except Exception as exc:
            raise cli.AdoptionError("reversion failed, inspect gzlite rollback --pending") from exc
        raise
    # A failure after state replacement may already have committed acceptance.
    # Do not reverse a transaction after this point.
    store.finish(saved, "completed")


def execute(
    plan: FreshenPlan,
    verify: Callable[[], None],
    *,
    verify_reversion: Callable[[], None] | None = None,
) -> str:
    saved = store.begin(plan)
    # Watch the read-only inputs during apply without making them part of
    # the later undo contract.
    observed = dict.fromkeys(plan.missing) | plan.inputs | plan.before
    entries = saved.entries.copy()
    for name, mode in plan.modes.items():
        data = observed.get(name)
        entries.setdefault(name, store.Entry(name not in observed, data, mode, data, mode))
    _run(saved, verify, verify_reversion, watched=replace(saved, entries=entries))
    return saved.update_id


def restore(
    root: Path,
    update_id: str | None,
    *,
    pending: bool,
    fingerprint: str | None,
    verify: Callable[[], None],
    verify_reversion: Callable[[], None] | None = None,
) -> dict[str, object]:
    if pending != (update_id is None):
        raise cli.AdoptionError("select either pending recovery or one update")
    saved = store.pending(root) if update_id is None else store.load(root, update_id)
    if not pending and saved.phase != "completed":
        raise cli.AdoptionError("use pending recovery")
    current = _inspect(saved, None if pending else _target(saved, True))
    updated = pending and saved.direction == "undo"
    goal = _destination(saved, updated, current)
    direction = f"recover-{saved.direction}" if pending else "undo"
    paths = [
        name for name in (list(goal) if updated else reversed(goal)) if current[name] != goal[name]
    ]
    payload = [
        str(root.resolve()),
        saved.update_id,
        saved.record,
        saved.phase,
        saved.fingerprint,
        direction,
        paths,
        current,
        goal,
    ]
    digest = hashlib.sha256(
        json.dumps(payload, default=lambda data: hashlib.sha256(data).hexdigest()).encode()
    ).hexdigest()
    folder = store.location(root) / saved.update_id
    if fingerprint is not None and digest != fingerprint:
        raise cli.AdoptionError("stale rollback fingerprint")
    if fingerprint is not None and pending:
        _move(saved, current, updated, verify)
        store.finish(saved, "aborted")
    elif fingerprint is not None:
        _run(store.begin_undo(saved), verify, verify_reversion)
    return {
        "status": "preview" if fingerprint is None else "applied",
        "fingerprint": digest,
        "update_id": saved.update_id,
        "direction": direction,
        "paths": paths,
        "recovery": str(folder),
    }
