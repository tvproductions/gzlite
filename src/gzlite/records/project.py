"""Project and filesystem boundary of the lite records commands."""

import json
import stat
import subprocess
from dataclasses import dataclass
from pathlib import Path

from gzlite.gitenv import clean_git_env
from gzlite.paths import STATE_DIRECTORY, is_link, space_free, validate_state_directory
from gzlite.project_settings import validate_settings

ARTIFACTS = ("requirements", "backlog", "roadmap", "work", "releases", "changelog")
VIEWS = {name: Path(f"{name.upper()}.md") for name in ARTIFACTS}
SIDECARS = {name: Path(STATE_DIRECTORY) / "records" / f"{name}.json" for name in ARTIFACTS}
MANAGED = (*VIEWS.values(), *SIDECARS.values())
PROFILE = Path(".gz-skills/settings.json")


def safe_path(path: Path, *, directory: bool = False) -> Path:
    """Reject unsafe path components before opening a managed file."""
    path = space_free(path)
    for item in (*reversed(path.parents), path):
        try:
            info = item.lstat()
        except FileNotFoundError:
            continue
        expects_directory = item != path or directory
        if is_link(item) or not (
            stat.S_ISDIR(info.st_mode)
            if expects_directory
            else stat.S_ISREG(info.st_mode) and info.st_nlink == 1
        ):
            raise ValueError(f"unsafe records path: {item}")
    return path


def read_optional(path: Path) -> bytes | None:
    """Read a safe destination while preserving absence as a distinct state."""
    safe_path(path)
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


@dataclass(frozen=True, slots=True)
class RecordsProject:
    """Owning worktree and its worktree-specific Git state."""

    root: Path
    admin: Path

    def git(
        self, *args: str, check: bool = True, data: bytes | None = None
    ) -> subprocess.CompletedProcess[bytes]:
        """Run Git against this checkout without inherited repository overrides."""
        return subprocess.run(
            ["git", "-C", str(self.root), *args],
            env=clean_git_env(),
            input=data,
            capture_output=True,
            check=check,
        )

    def read_files(self) -> dict[Path, bytes | None]:
        """Read the canonical paths without following filesystem aliases."""
        return {path: read_optional(self.root / path) for path in MANAGED}

    def profile(self) -> bytes:
        """Read the exact setup bytes and require an explicit lite selection."""
        raw = read_optional(self.root / PROFILE)
        if raw is None:
            raise ValueError("PENDING profile selection")
        data = json.loads(raw.decode("utf-8"))
        validate_settings(data)
        if data["profile"] is None:
            raise ValueError("PENDING profile selection")
        if data["profile"] != "lite":
            raise ValueError("records requires the lite profile")
        return raw


def open_project(root: Path) -> RecordsProject:
    """Resolve a supported worktree and validate its selected profile."""
    root = safe_path(root.absolute(), directory=True).resolve(strict=True)
    if (root / ".gzkit").exists() or (root / ".gzkit").is_symlink():
        raise ValueError("conflicting .gzkit project authority")
    validate_state_directory(root)
    checkout = RecordsProject(root, root)
    checkout.profile()
    top = checkout.git("rev-parse", "--show-toplevel").stdout.decode().strip()
    if Path(top).resolve() != root:
        raise ValueError("records requires the owning Git checkout root")
    admin = checkout.git("rev-parse", "--absolute-git-dir").stdout.decode().strip()
    return RecordsProject(root, safe_path(Path(admin), directory=True))
