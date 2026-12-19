"""Checkout-private, recoverable replacement of the effective Codex settings."""

import errno
import hashlib
import json
import os
import re
import stat
import subprocess
import tempfile
from collections.abc import Callable, Generator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from gzlite.gitenv import clean_git_env
from gzlite.paths import is_link

_PENDING = "pending.json"
_RETRY = "run gzlite codex-activation --project ROOT --recover --apply"


def _git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), "rev-parse", *args], capture_output=True, env=clean_git_env()
    )
    if result.returncode:
        raise ValueError("Codex activation requires a Git checkout with a commit")
    return os.fsdecode(result.stdout).rstrip("\r\n")


def _check(path: Path, *, directory: bool = False) -> None:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return
    valid = (
        stat.S_ISDIR(info.st_mode)
        if directory
        else (stat.S_ISREG(info.st_mode) and info.st_nlink == 1)
    )
    if not valid or is_link(path):
        raise ValueError(f"unsafe Codex activation path: {path}")


def _git_marker(root: Path) -> tuple[int, int, bytes | None]:
    marker = root / ".git"
    _check(marker, directory=marker.is_dir())
    info = marker.lstat()
    return info.st_dev, info.st_ino, marker.read_bytes() if stat.S_ISREG(info.st_mode) else None


@dataclass(frozen=True)
class _LockedGitDirectory:
    root: Path
    directory: Path
    marker: tuple[int, int, bytes | None]
    fd: int

    def checked_path(self) -> Path:
        try:
            live = self.directory.lstat()
            locked = os.fstat(self.fd)
            if (live.st_dev, live.st_ino) == (locked.st_dev, locked.st_ino) and _git_marker(
                self.root
            ) == self.marker:
                return self.directory
        except FileNotFoundError as error:
            raise ValueError("Git directory changed while recovery was locked") from error
        raise ValueError("Git directory changed while recovery was locked")


_LOCKED_GIT: ContextVar[_LockedGitDirectory | None] = ContextVar("_LOCKED_GIT", default=None)


@contextmanager
def _use_locked_git_directory(
    root: Path, admin: Path, marker: tuple[int, int, bytes | None], fd: int
) -> Generator[None]:
    """Reuse a Git-resolved directory for the lifetime of its checkout lock."""
    token = _LOCKED_GIT.set(_LockedGitDirectory(root, admin, marker, fd))
    try:
        yield
    finally:
        _LOCKED_GIT.reset(token)


def state_dir(root: Path) -> Path:
    """Locate worktree-specific Git metadata without creating anything."""
    locked = _LOCKED_GIT.get()
    if locked is not None and root == locked.root:
        admin = locked.checked_path()
    else:
        _check(root / ".git", directory=(root / ".git").is_dir())
        top, git_dir = _git(root, "--show-toplevel", "--absolute-git-dir").splitlines()
        if Path(top).resolve() != root.resolve():
            raise ValueError("Codex activation requires the checkout root")
        admin = Path(git_dir)
    directory = admin / "gzlite-codex"
    if directory.parent.resolve().is_relative_to(
        root.resolve()
    ) and not directory.parent.resolve().is_relative_to(root.resolve() / ".git"):
        raise ValueError("Git metadata must not be stageable inside the checkout")
    _check(directory.parent, directory=True)
    _check(directory, directory=True)
    if directory.exists() and os.name != "nt" and directory.stat().st_mode & 0o077:
        raise ValueError(f"Codex activation directory must be private: {directory}")
    return directory


def read_optional(path: Path) -> bytes | None:
    """Read a regular file, distinguishing absence from empty content."""
    _check(path.parent, directory=True)
    _check(path)
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def pending(root: Path) -> bool:
    """Inspect transaction status without locking or preparing any files."""
    return read_optional(state_dir(root) / _PENDING) is not None


def _sync(directory: Path) -> None:
    if os.name == "nt":
        return
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    except OSError as error:
        if error.errno not in (errno.EINVAL, errno.ENOTSUP):
            raise
    finally:
        os.close(fd)


@contextmanager
def _locked(root: Path) -> Generator[Path]:
    directory = state_dir(root)
    directory.mkdir(mode=0o700, exist_ok=True)
    _sync(directory.parent)
    lock = directory / "lock"
    _check(lock)
    with lock.open("a+b") as stream:
        try:
            if os.name == "nt":
                import msvcrt

                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise ValueError("Codex activation checkout busy") from error
        yield directory


@contextmanager
def apply_lock(root: Path) -> Generator[Path]:
    """Hold across review validation, native preparation, switch and verification."""
    with _locked(root) as directory:
        if read_optional(directory / _PENDING) is not None:
            raise ValueError(f"interrupted Codex activation, {_RETRY}")
        yield directory


@contextmanager
def _staged(path: Path, data: bytes, mode: int, *, journal: Path | None = None) -> Generator[Path]:
    _check(path.parent, directory=True)
    _check(path)
    directory = journal.parent if journal is not None else path.parent
    _check(directory, directory=True)
    if directory.stat().st_dev != path.parent.stat().st_dev:
        raise ValueError("private Git metadata and Codex settings require the same filesystem")
    fd, name = tempfile.mkstemp(dir=directory, prefix=".gzlite-", suffix=".tmp")
    temp = Path(name)
    expected = None
    try:
        with os.fdopen(fd, "wb") as stream:
            if os.name == "nt":
                temp.chmod(mode)
            else:
                os.fchmod(fd, mode)
            info = os.fstat(fd)
            expected = [_digest(data), stat.S_IMODE(info.st_mode), info.st_dev, info.st_ino]
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if _identity(temp) != expected:
            raise ValueError("private staging file changed")
        if journal is not None:
            state = json.loads(journal.read_bytes())
            state["scratch"] = [temp.name, expected]
            write_private(journal, json.dumps(state).encode())
        yield temp
    finally:
        if expected is not None and _identity(temp) == expected:
            temp.unlink()


def _clean_scratch(directory: Path, scratch: list[object]) -> None:
    name, expected = scratch
    if not isinstance(name, str) or not re.fullmatch(r"\.gzlite-[a-z0-9_]{8}\.tmp", name):
        raise ValueError("invalid scratch path")
    path = directory / name
    current = _identity(path)
    if current == [None]:
        return
    if current != expected:
        raise ValueError("scratch file replaced")
    path.unlink()


def write_private(path: Path, data: bytes) -> None:
    """Replace one file atomically inside the private checkout directory."""
    with _staged(path, data, 0o600) as temp:
        os.replace(temp, path)
    _sync(path.parent)


def _digest(data: bytes | None) -> str | None:
    return None if data is None else hashlib.sha256(data).hexdigest()


def _identity(path: Path) -> list[int | str | None]:
    data = read_optional(path)
    if data is None:
        return [None]
    info = path.lstat()
    return [_digest(data), stat.S_IMODE(info.st_mode), info.st_dev, info.st_ino]


def _finish(directory: Path) -> None:
    (directory / _PENDING).unlink()
    _sync(directory)
    (directory / "before.toml").unlink(missing_ok=True)
    (directory / "before-base.toml").unlink(missing_ok=True)


def _restore_base(applied: Path, base: bytes | None) -> None:
    """Restore the previous merge base, including its absence."""
    if read_optional(applied) != base:
        if base is None:
            applied.unlink()
        else:
            write_private(applied, base)


def _restore_settings(
    config: Path,
    prior: bytes | None,
    mode: int,
    current: list[int | str | None],
    journal: Path,
    candidate: object,
) -> list[int | str | None]:
    if current != candidate:
        if current[0] != _digest(prior) or (prior is not None and current[1] != mode):
            raise ValueError("settings changed")
        return current
    if prior is None:
        if _identity(config) != current:
            raise ValueError("settings changed")
        config.unlink()
        return [None]
    with _staged(config, prior, mode, journal=journal) as temp:
        restored = cast("list[int | str | None]", json.loads(journal.read_bytes())["scratch"][1])
        if (
            restored[:2] != [_digest(prior), mode]
            or _identity(temp) != restored
            or _identity(config) != current
        ):
            raise ValueError("settings changed")
        os.replace(temp, config)
        return restored


def _restore(directory: Path, config: Path) -> None:
    raw = read_optional(directory / _PENDING)
    if raw is None:
        return
    try:
        journal = json.loads(raw)
        prior = read_optional(directory / "before.toml")
        base = read_optional(directory / "before-base.toml")
        current = _identity(config)
        if "scratch" in journal:
            _clean_scratch(directory, journal["scratch"])
        if (
            journal["before"] != _digest(prior)
            or journal["base"] != _digest(base)
            or _digest(read_optional(directory / "applied.toml"))
            not in (journal["base"], journal["source"])
        ):
            raise ValueError("backup or merge base changed")
        mode = journal["mode"]
        if type(mode) is not int or not 0 <= mode <= 0o777:
            raise ValueError("invalid permissions")
        restored = _restore_settings(
            config, prior, mode, current, directory / _PENDING, journal["candidate"]
        )
        _sync(config.parent)
        _sync(directory)
        applied = directory / "applied.toml"
        _restore_base(applied, base)
        if _identity(config) != restored or read_optional(applied) != base:
            raise ValueError("settings changed during rollback")
    except (KeyError, TypeError, ValueError, IndexError) as error:
        raise ValueError(
            f"manual recovery required: preserve {config} and compare with "
            f"{directory}/before.toml and pending.json before retrying"
        ) from error
    _finish(directory)


def recover(root: Path) -> str:
    """Restore interrupted work without changing Git or requiring native skills."""
    with _locked(root) as directory:
        if read_optional(directory / _PENDING) is None:
            return "no interrupted Codex activation"
        _restore(directory, root / ".codex/config.toml")
        return "restored prior Codex configuration"


def _save_optional(path: Path, content: bytes | None) -> None:
    if content is None:
        path.unlink(missing_ok=True)
    else:
        write_private(path, content)


def _require_source(source: bytes | None, desired: bytes | None) -> bytes:
    selected = desired if source is None else source
    if selected is None:
        raise ValueError("missing Codex source")
    return selected


def replace_verified(
    root: Path,
    candidate: bytes,
    verify: Callable[[], None],
    *,
    recheck: Callable[[], None] | None = None,
    source: bytes | None = None,
) -> None:
    """Switch under apply_lock. Process termination leaves explicit recovery pending."""
    directory = state_dir(root)
    if read_optional(directory / _PENDING) is not None:
        raise ValueError(f"interrupted Codex activation, {_RETRY}")
    config = root / ".codex/config.toml"
    tracked = config.with_name("config.source.toml")
    head = _git(root, "--verify", "HEAD")
    desired = read_optional(tracked)
    source = _require_source(source, desired)
    start = _identity(config)
    prior = read_optional(config)
    applied = directory / "applied.toml"
    base = read_optional(applied)
    mode = stat.S_IMODE(config.stat().st_mode) if prior is not None else 0o600
    if mode > 0o777 or start[0] != _digest(prior):
        raise ValueError("unsafe or changed Codex settings")

    def check_inputs() -> None:
        if (
            _git(root, "--verify", "HEAD") != head
            or read_optional(tracked) != desired
            or read_optional(applied) != base
        ):
            raise ValueError("stale Codex activation inputs")

    if _identity(config) != start:
        raise ValueError("stale Codex settings")
    _save_optional(directory / "before.toml", prior)
    _save_optional(directory / "before-base.toml", base)
    journal = directory / _PENDING
    snapshot = dict(
        head=head,
        before=_digest(prior),
        mode=mode,
        candidate=None,
        base=_digest(base),
        source=_digest(source),
    )
    write_private(journal, json.dumps(snapshot).encode())
    try:
        with _staged(config, candidate, mode, journal=journal) as temp:
            state = json.loads(journal.read_bytes())
            owner = state["scratch"][1]
            state["candidate"] = owner
            write_private(journal, json.dumps(state).encode())
            check_inputs()
            if recheck is not None:
                recheck()
            if (
                owner[0] != _digest(candidate)
                or _identity(temp) != owner
                or _identity(config) != start
            ):
                raise ValueError("stale Codex settings")
            os.replace(temp, config)
        _sync(config.parent)
        _sync(directory)
        if _identity(config) != owner:
            raise ValueError("Codex settings changed before verification")
        verify()
        check_inputs()
        if _identity(config) != owner:
            raise ValueError("Codex settings changed during verification")
        write_private(applied, source)
    except Exception:
        _restore_failed_replacement(directory, config)
        raise
    _finish(directory)


def _restore_failed_replacement(directory: Path, config: Path) -> None:
    try:
        _restore(directory, config)
    except OSError as error:
        raise ValueError(f"Codex rollback failed, {_RETRY}") from error
