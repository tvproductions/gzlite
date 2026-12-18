"""Per-checkout writer guard and an exact-byte durable write journal."""

import errno
import os
import re
import stat
import tempfile
import uuid
from collections.abc import Generator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from gzlite.records.plans import InitPlan, _pack, _unpack
from gzlite.records.project import MANAGED, RecordsProject, read_optional, safe_path
from gzlite.records.schema import exact, json_bytes, read_json, require
from gzlite.records.transfer import read_pinned_source, validate_source_ref
from gzlite.records.views import sha

FORMAT = "gzlite-records-transaction/v1"


@dataclass(frozen=True, slots=True)
class ChangeSet:
    operation: str
    digest: str
    starting: dict[Path, bytes | None]
    candidate: dict[Path, bytes]
    profile_sha256: str
    archive: tuple[dict[str, Any], str] | None = None

    @property
    def participants(self) -> tuple[Path, ...]:
        """List changed files in the fixed managed path order."""
        return tuple(path for path in MANAGED if self.starting[path] != self.candidate[path])


@dataclass(frozen=True, slots=True)
class RecoveryReport:
    action: str
    digest: str
    paths: tuple[Path, ...] = ()


def from_init_plan(plan: InitPlan) -> ChangeSet:
    """Carry reviewed plan bytes and archive identity into the journal input."""
    return ChangeSet(
        "init", plan.digest, plan.starting, plan.candidate, plan.profile_sha256, plan.archive
    )


def from_render(
    starting: Mapping[Path, bytes], candidate: Mapping[Path, bytes], profile_sha256: str
) -> ChangeSet:
    """Bind a render to its exact sidecar and Markdown candidate."""
    digest = sha(json_bytes({key.as_posix(): sha(candidate[key]) for key in MANAGED}))
    return ChangeSet("render", digest, dict(starting), dict(candidate), profile_sha256)


def _directory(project: RecordsProject) -> Path:
    return safe_path(project.admin / "gzlite-records", directory=True)


def _active(project: RecordsProject) -> Path:
    return _directory(project) / "active"


def _lock(descriptor: int) -> None:
    if os.name == "nt":
        import msvcrt

        os.lseek(descriptor, 0, os.SEEK_SET)
        msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
    else:
        import fcntl

        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)


def _unlock(descriptor: int) -> None:
    if os.name == "nt":
        import msvcrt

        os.lseek(descriptor, 0, os.SEEK_SET)
        msvcrt.locking(descriptor, msvcrt.LK_UNLCK, 1)
    else:
        import fcntl

        fcntl.flock(descriptor, fcntl.LOCK_UN)


def _remove_private_snapshot(path: Path) -> None:
    """Remove only recognized private transaction files."""
    safe_path(path, directory=True)
    entries = list(path.iterdir())
    require(
        all(entry.name in {"manifest.json", "manifest.sha256"} for entry in entries),
        f"unexpected records transaction contents: {path}",
    )
    for entry in entries:
        safe_path(entry)
    for entry in entries:
        entry.unlink()
    path.rmdir()
    _flush(path.parent)


def _clean_private_snapshots(directory: Path) -> None:
    """Clean interrupted preparation or finalized snapshots under the guard."""
    for path in directory.iterdir():
        if re.fullmatch(r"preparing-[a-z0-9_]{8}|finalized-[a-f0-9]{32}", path.name):
            _remove_private_snapshot(path)


@contextmanager
def guard(project: RecordsProject) -> Generator[None]:
    """Coordinate reads and writes using a stable, worktree-private lock."""
    directory = _directory(project)
    directory.mkdir(mode=0o700, exist_ok=True)
    lockfile = safe_path(directory / "lock")
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
    descriptor = os.open(lockfile, flags, 0o600)
    try:
        info = os.fstat(descriptor)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "unsafe records lock")
        try:
            _lock(descriptor)
        except OSError as error:
            if error.errno in (errno.EAGAIN, errno.EACCES, errno.EDEADLK):
                raise ValueError("records checkout is busy") from error
            raise
        try:
            _clean_private_snapshots(directory)
            yield
        finally:
            _unlock(descriptor)
    finally:
        os.close(descriptor)


def _flush(directory: Path) -> None:
    """Flush directory updates where the platform exposes directory sync."""
    if os.name == "nt":
        return
    descriptor = os.open(directory, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        try:
            os.fsync(descriptor)
        except OSError as error:
            if error.errno not in (errno.EINVAL, errno.ENOTSUP):
                raise
    finally:
        os.close(descriptor)


def _write_exclusive(path: Path, raw: bytes, mode: int) -> None:
    descriptor = os.open(
        path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), mode
    )
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def _exists(path: Path) -> bool:
    return os.path.lexists(path)


def assert_no_pending(project: RecordsProject) -> None:
    """Require recovery before starting an ordinary records operation."""
    if _exists(_active(project)):
        raise ValueError("PENDING records transaction; run gzlite records recover")


def _reserve(project: RecordsProject, participants: tuple[Path, ...]) -> dict[Path, Path]:
    scratch = {
        path: path.with_name(f".gzlite-records-{uuid.uuid4().hex}.tmp") for path in participants
    }
    for path in scratch.values():
        require(not _exists(project.root / path), f"scratch path already exists: {path}")
    return scratch


def _parents(project: RecordsProject, participants: tuple[Path, ...]) -> tuple[Path, ...]:
    """Record exactly the absent parent directories this write may create."""
    result: set[Path] = set()
    for path in participants:
        for parent in path.parents:
            if parent != Path(".") and not _exists(project.root / parent):
                safe_path(project.root / parent, directory=True)
                result.add(parent)
    return tuple(sorted(result, key=lambda path: (len(path.parts), path.as_posix())))


def _check_archive(project: RecordsProject, archive: tuple[dict[str, Any], str] | None) -> None:
    """Revalidate the retained archive before completing local cutover."""
    if archive is not None:
        reference, digest = archive
        require(
            sha(read_pinned_source(project, reference)) == digest, "records archive bytes changed"
        )


def _check_start(project: RecordsProject, change: ChangeSet) -> None:
    """Recheck the profile and exact starting bytes before transaction activation."""
    require(sha(project.profile()) == change.profile_sha256, "STALE lite profile")
    require(project.read_files() == change.starting, "STALE managed records paths")
    _check_archive(project, change.archive)


def _prepare(
    project: RecordsProject,
    change: ChangeSet,
    scratch: dict[Path, Path],
    parents: tuple[Path, ...],
) -> None:
    """Make snapshots durable before exposing the active transaction."""
    directory = _directory(project)
    pending = Path(tempfile.mkdtemp(prefix="preparing-", dir=directory))
    manifest = {
        "format": FORMAT,
        "root": str(project.root),
        "operation": change.operation,
        "operation_digest": change.digest,
        "profile": change.profile_sha256,
        "archive": change.archive,
        "parents": [path.as_posix() for path in parents],
        "paths": {
            path.as_posix(): {
                "start": _pack(change.starting[path]),
                "candidate": _pack(change.candidate[path]),
                "scratch": scratch[path].as_posix() if path in scratch else None,
            }
            for path in MANAGED
        },
    }
    raw = json_bytes(manifest)
    _write_exclusive(pending / "manifest.json", raw, 0o600)
    _write_exclusive(pending / "manifest.sha256", sha(raw).encode(), 0o600)
    _flush(pending)
    pending.rename(_active(project))
    _flush(directory)


def _replace(
    root: Path, relative: Path, expected: bytes | None, candidate: bytes | None, scratch: Path
) -> None:
    """Replace one verified destination through its reserved exclusive scratch path."""
    destination = root / relative
    require(
        read_optional(destination) == expected, f"RECOVERY CONFLICT {relative} changed before write"
    )
    if candidate is None:
        if expected is not None:
            destination.unlink()
    else:
        mode = stat.S_IMODE(destination.stat().st_mode) if expected is not None else 0o666
        staged = safe_path(root / scratch)
        _write_exclusive(staged, candidate, mode)
        if expected is not None:
            os.chmod(staged, mode)
        require(
            read_optional(destination) == expected,
            f"RECOVERY CONFLICT {relative} changed during preparation",
        )
        os.replace(staged, destination)
    _flush(destination.parent)
    require(
        read_optional(destination) == candidate, f"RECOVERY CONFLICT {relative} differs after write"
    )


def _finish(project: RecordsProject) -> None:
    """Retire the active manifest before removing its private recovery bytes."""
    active = _active(project)
    retired = active.with_name(f"finalized-{uuid.uuid4().hex}")
    active.rename(retired)
    _flush(retired.parent)
    _remove_private_snapshot(retired)


def apply(project: RecordsProject, change: ChangeSet) -> tuple[Path, ...]:
    """Apply an already validated candidate while the caller holds the guard."""
    assert_no_pending(project)
    require(
        set(change.starting) == set(change.candidate) == set(MANAGED), "invalid managed change set"
    )
    _check_start(project, change)
    changed = change.participants
    if not changed:
        return ()
    scratch, parents = _reserve(project, changed), _parents(project, changed)
    _prepare(project, change, scratch, parents)
    for parent in parents:
        absolute = safe_path(project.root / parent, directory=True)
        absolute.mkdir(exist_ok=True)
        _flush(absolute.parent)
    for path in changed:
        _replace(project.root, path, change.starting[path], change.candidate[path], scratch[path])
    require(project.read_files() == change.candidate, "RECOVERY CONFLICT candidate changed")
    require(
        sha(project.profile()) == change.profile_sha256, "RECOVERY CONFLICT lite profile changed"
    )
    _check_archive(project, change.archive)
    _finish(project)
    return changed


def _scratch_name(relative: Path, value: Any) -> Path:
    """Validate that a reserved scratch path shares the managed file's parent."""
    require(isinstance(value, str), "invalid reserved scratch path")
    path = Path(value)
    require(
        path.parent == relative.parent
        and bool(re.fullmatch(r"\.gzlite-records-[a-f0-9]{32}\.tmp", path.name)),
        "invalid reserved scratch path",
    )
    return path


def _load(project: RecordsProject) -> tuple[ChangeSet, dict[Path, Path], tuple[Path, ...], str]:
    """Validate journal bytes and restrict recovery paths to managed entries."""
    active = safe_path(_active(project), directory=True)
    raw = safe_path(active / "manifest.json").read_bytes()
    digest = sha(raw)
    require(
        safe_path(active / "manifest.sha256").read_bytes() == digest.encode(),
        "RECOVERY CONFLICT corrupt manifest",
    )
    value = read_json(raw)
    exact(
        value,
        {
            "format",
            "root",
            "operation",
            "operation_digest",
            "profile",
            "archive",
            "parents",
            "paths",
        },
        "transaction",
    )
    require(
        value["format"] == FORMAT
        and value["root"] == str(project.root)
        and value["operation"] in ("init", "render", "continuation"),
        "invalid transaction identity",
    )
    exact(value["paths"], {path.as_posix() for path in MANAGED}, "transaction paths")
    starting: dict[Path, bytes | None] = {}
    candidate: dict[Path, bytes] = {}
    scratch: dict[Path, Path] = {}
    for path in MANAGED:
        row = value["paths"][path.as_posix()]
        exact(row, {"start", "candidate", "scratch"}, "transaction path")
        starting[path] = _unpack(row["start"])
        result = _unpack(row["candidate"])
        require(result is not None, "missing candidate bytes")
        assert result is not None
        candidate[path] = result
        if starting[path] != result:
            scratch[path] = _scratch_name(path, row["scratch"])
        else:
            require(row["scratch"] is None, "unexpected scratch path")
    parents = tuple(Path(item) for item in value["parents"])
    allowed = {parent for relative in scratch for parent in relative.parents if parent != Path(".")}
    require(
        len(parents) == len(set(parents)) and set(parents) <= allowed,
        "invalid transaction directories",
    )
    archive = value["archive"]
    if archive is not None:
        require(
            isinstance(archive, list) and len(archive) == 2 and isinstance(archive[1], str),
            "invalid transaction archive",
        )
        validate_source_ref(archive[0])
        archive = (archive[0], archive[1])
    return (
        ChangeSet(
            value["operation"],
            value["operation_digest"],
            starting,
            candidate,
            value["profile"],
            archive,
        ),
        scratch,
        parents,
        digest,
    )


def _inspect(
    project: RecordsProject,
    change: ChangeSet,
    scratch: dict[Path, Path],
    manifest_digest: str,
) -> tuple[RecoveryReport, dict[Path, bytes | None], dict[Path, bytes | None]]:
    """Classify recorded file states and bind them to the recovery preview digest."""
    require(
        sha(project.profile()) == change.profile_sha256, "RECOVERY CONFLICT lite profile changed"
    )
    live = project.read_files()
    staged = {}
    states: set[str] = set()
    for path in MANAGED:
        start, candidate, observed = change.starting[path], change.candidate[path], live[path]
        if path not in scratch:
            require(observed == start, f"RECOVERY CONFLICT {path} changed")
            continue
        require(
            observed in (start, candidate),
            f"RECOVERY CONFLICT {path} differs from start and candidate",
        )
        states.add("start" if observed == start else "candidate")
        raw = read_optional(project.root / scratch[path])
        staged[path] = raw
        require(
            raw is None
            or (start is not None and start.startswith(raw))
            or candidate.startswith(raw),
            f"RECOVERY CONFLICT unexpected scratch bytes for {path}",
        )
    if states == {"candidate"}:
        _check_archive(project, change.archive)
        action = "all-candidate"
    elif states == {"start"}:
        action = "all-starting"
    else:
        action = "mixed"
    proof = {
        "manifest": manifest_digest,
        "live": {path.as_posix(): _pack(raw) for path, raw in live.items()},
        "scratch": {path.as_posix(): _pack(raw) for path, raw in staged.items()},
    }
    return RecoveryReport(action, sha(json_bytes(proof)), change.participants), live, staged


def inspect_recovery(project: RecordsProject) -> RecoveryReport:
    """Classify the exact observed states without modifying managed paths."""
    if not _exists(_active(project)):
        return RecoveryReport("none", "")
    change, scratch, _, digest = _load(project)
    return _inspect(project, change, scratch, digest)[0]


def _remove_verified_staging(
    root: Path, scratch: dict[Path, Path], staged: dict[Path, bytes | None]
) -> None:
    for relative, raw in staged.items():
        if raw is not None:
            path = root / scratch[relative]
            require(read_optional(path) == raw, f"RECOVERY CONFLICT {path} changed")
            path.unlink()
            _flush(path.parent)


def recover(project: RecordsProject, expected_sha256: str) -> RecoveryReport:
    """Execute only the recovery action tied to the reviewed state digest."""
    change, scratch, parents, digest = _load(project)
    report, observed, staged = _inspect(project, change, scratch, digest)
    require(report.digest == expected_sha256.removeprefix("sha256:"), "STALE recovery preview")
    _remove_verified_staging(project.root, scratch, staged)
    if report.action == "mixed":
        for relative in reversed(report.paths):
            if observed[relative] != change.starting[relative]:
                _replace(
                    project.root,
                    relative,
                    observed[relative],
                    change.starting[relative],
                    scratch[relative],
                )
    if report.action != "all-candidate":
        require(
            project.read_files() == change.starting,
            "RECOVERY CONFLICT rollback did not restore starting state",
        )
        for parent in reversed(parents):
            path = safe_path(project.root / parent, directory=True)
            if path.is_dir() and not any(path.iterdir()):
                path.rmdir()
                _flush(path.parent)
    else:
        require(project.read_files() == change.candidate, "RECOVERY CONFLICT candidate changed")
        _check_archive(project, change.archive)
    _finish(project)
    return report
