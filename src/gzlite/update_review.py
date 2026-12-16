"""Export a private, reproducible view of freshen and review exact candidate bytes."""

import hashlib
import os
import re
import stat
from dataclasses import replace
from pathlib import Path

from gzlite import cli, codex_recovery
from gzlite.drift import EDITED, NATIVE_FOLLOW_UP
from gzlite.fingerprint import canonical, fingerprint
from gzlite.fragment_merge import merge_fragment, validate_fragment
from gzlite.freshen import FreshenPlan, plan_freshen
from gzlite.paths import ADOPTER_FRAGMENT as FRAGMENT
from gzlite.paths import BUNDLE_LOCK, MIGRATED_DIRECTORY

_EDITABLE = f"proposed/{FRAGMENT}"
_LINKS = re.compile(
    rb"(?<!!)(?<!\\)\[(?:identified ADR policy|immutable canonical source)\]\([^)]*\)"
)


def _digest(data: bytes | None) -> str | None:
    return hashlib.sha256(data).hexdigest() if data is not None else None


def _git_ancestor(path: Path) -> bool:
    # Include gitfiles, bare repositories and separate administrative directories.
    return (path / ".git").exists(follow_symlinks=False) or (
        (path / "HEAD").is_file()
        and ((path / "objects").is_dir() or (path / "commondir").is_file())
    )


def _location(root: Path, directory: Path) -> Path:
    if os.name != "posix":
        raise cli.AdoptionError("candidate requires private POSIX storage")
    admin = codex_recovery.state_dir(root).parent.resolve()
    common = Path(codex_recovery._git(root, "--path-format=absolute", "--git-common-dir")).resolve()
    parent = directory.parent.resolve(strict=True)
    protected = (root, admin, common)
    if directory.name in ("", "..") or any(
        _git_ancestor(ancestor) or any(path.samefile(ancestor) for path in protected)
        for ancestor in (parent, *parent.parents)
    ):
        raise cli.AdoptionError("choose a new directory outside the project and Git metadata")
    return admin


def _observe(plan: FreshenPlan) -> None:
    observed = dict.fromkeys(plan.missing) | plan.inputs | plan.before
    folders = set(plan.directories)
    for name in observed:
        folders.update(p.as_posix() for p in Path(name).parents if p != Path("."))
    for name in sorted(folders | observed.keys()):
        path = plan.root / name
        codex_recovery._check(path, directory=name in folders)
        try:
            plan.modes[name] = stat.S_IMODE(path.lstat().st_mode)
        except FileNotFoundError:
            plan.modes[name] = None
        if name in observed and codex_recovery.read_optional(path) != observed[name]:
            raise cli.AdoptionError("project changed during review")


def _fixed(plan: FreshenPlan) -> None:
    for item in plan.replaced:
        if item["why"] == EDITED and item["path"] != FRAGMENT:
            raise cli.AdoptionError("reconcile adapted managed files before review")


def _set_fragment(plan: FreshenPlan, content: bytes) -> None:
    local = plan.inputs[FRAGMENT]
    plan.retained_fragment = content != plan.stock[FRAGMENT]
    plan.next = [NATIVE_FOLLOW_UP]
    if plan.retained_fragment:
        plan.next.append("The reviewed fragment differs from the stock template.")
    if content != local:
        plan.writes[FRAGMENT] = content.decode()
        plan.status = "preview"
        return
    plan.writes.pop(FRAGMENT, None)
    for item in plan.replaced.copy():
        if item["path"] == FRAGMENT:
            plan.writes.pop(item["saved_to"], None)
            plan.replaced.remove(item)
    if not (plan.writes or plan.deletes or plan.directories):
        plan.status = "current"


def _candidate(root: Path, ref: str, directory: Path):
    try:
        plan = plan_freshen(root, ref, reviewed=True)
    except cli.AdoptionError, ValueError, KeyError, TypeError, AttributeError, OSError:
        raise cli.AdoptionError(
            "cannot plan review, verify adoption history, lock and managed files"
        ) from None
    admin = _location(plan.root, directory)
    _fixed(plan)
    _observe(plan)
    merge = merge_fragment(plan.original[FRAGMENT], plan.inputs[FRAGMENT], plan.stock[FRAGMENT])
    names = set(plan.before)
    local = {name: data for name, data in plan.before.items() if data is not None}
    target = dict(plan.stock)
    # Keep the planner's backup intact until the reviewer chooses the final bytes.
    stock_plan = plan
    plan = replace(plan, writes=plan.writes.copy(), replaced=plan.replaced.copy())
    _set_fragment(plan, merge.content)
    proposed = {name: data for name, data in local.items() if name not in plan.deletes}
    proposed.update({name: value.encode() for name, value in plan.writes.items()})
    views = {"original": plan.original, "local": local, "target": target, "proposed": proposed}
    files = {
        f"{view}/{name}": data for view, entries in views.items() for name, data in entries.items()
    }
    operations = {
        name: {
            "owner": "editable" if name == FRAGMENT else "fixed",
            "base": "historical"
            if name in plan.original
            else "generated"
            if name == BUNDLE_LOCK or name.startswith(f"{MIGRATED_DIRECTORY}/")
            else "unproven",
            "action": "delete"
            if name in plan.deletes
            else "retain"
            if name not in plan.writes
            else "change"
            if name in local
            else "create",
            **{key: _digest(entries.get(name)) for key, entries in views.items()},
        }
        for name in sorted(names)
    }
    manifest = {
        "format": 1,
        "checkout": [str(plan.root), str(admin), admin.stat().st_dev, admin.stat().st_ino],
        "inputs": fingerprint(plan.inputs, plan.fingerprinted()),
        "missing": sorted(plan.missing),
        "modes": plan.modes,
        "operations": operations,
        "conflicts": list(merge.conflicts),
        "from": plan.from_revision,
        "to": ref,
        "directories": plan.directories,
        "hosts": plan.hosts,
        "backups": plan.replaced,
    }
    files["manifest.json"] = canonical(manifest) + b"\n"
    return stock_plan, files, manifest


def _private(info: os.stat_result) -> None:
    if info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise cli.AdoptionError("candidate must remain owner-only")


def _private_folder(path: Path) -> None:
    codex_recovery._check(path, directory=True)
    _private(path.lstat())


def _private_bytes(path: Path) -> bytes:
    # A save-by-rename may replace the entry after directory enumeration.
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(path, flags), "rb") as stream:
        info = os.fstat(stream.fileno())
        _private(info)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise cli.AdoptionError("candidate requires unlinked regular files")
        return stream.read()


def export_candidate(root: Path, ref: str, directory: Path) -> dict[str, object]:
    """Create only a new private directory. Its manifest is never a trusted input."""
    try:
        plan, files, manifest = _candidate(root, ref, directory)
        directory.mkdir(mode=0o700)
        _private_folder(directory)
        for name, content in files.items():
            path = directory / name
            for parent in reversed(Path(name).parents):
                folder = directory / parent
                folder.mkdir(mode=0o700, exist_ok=True)
                _private_folder(folder)
            with os.fdopen(
                os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb"
            ) as stream:
                stream.write(content)
        return {
            "status": "blocked" if manifest["conflicts"] else "candidate",
            "directory": str(directory),
            "conflicts": manifest["conflicts"],
            "operations": manifest["operations"],
            "hosts": plan.hosts,
            "backups": manifest["backups"],
            "directories": plan.directories,
            "fingerprint": None,
        }
    except (ValueError, OSError) as exc:
        raise cli.AdoptionError(
            "cannot export private candidate; check inputs and destination"
        ) from exc


def _read(directory: Path, expected: dict[str, bytes]) -> bytes:
    folders = {parent for name in expected for parent in Path(name).parents}
    paths = folders | {Path(name) for name in expected}
    for folder in sorted(folders):
        parent = directory / folder
        _private_folder(parent)
        if {entry.name for entry in parent.iterdir()} != {
            path.name for path in paths if path.parent == folder and path != folder
        }:
            raise cli.AdoptionError("candidate membership changed")
    content = b""
    for name, trusted in expected.items():
        data = _private_bytes(directory / name)
        if name == _EDITABLE:
            content = data
        elif data != trusted:
            raise cli.AdoptionError("stale candidate or modified fixed file")
    return content


def _protect_policy(stock: bytes, content: bytes) -> None:
    links = _LINKS.findall(stock)
    paragraphs = [part for part in stock.split(b"\n\n") if _LINKS.search(part)]
    if len(links) == 2 and len(paragraphs) == 1 and _LINKS.findall(content) == links:
        parts = content.replace(b"\r\n", b"\n").split(b"\n\n")
        if paragraphs[0] in parts:
            prefix = b"\n\n".join(parts[: parts.index(paragraphs[0])])
            if not re.search(rb"<|```|~~~", prefix):
                return
    raise cli.AdoptionError("preserve the visible target ADR policy paragraph")


def review_candidate(root: Path, ref: str, directory: Path, *, prepare_native: bool) -> FreshenPlan:
    """Reconstruct fixed outputs and bind the reviewed fragment and native intent."""
    try:
        plan, files, _ = _candidate(root, ref, directory)
        content = _read(directory, files)
        if b"GZLITE-CONFLICT" in content:
            plan.status = "blocked"
            plan.fingerprint = None
            return plan
        validate_fragment(content)
        _protect_policy(plan.stock[FRAGMENT], content)
        _set_fragment(plan, content)
        plan.prepare_native = prepare_native
        plan.fingerprint = fingerprint(
            plan.inputs,
            [
                _digest(files["manifest.json"]),
                plan.fingerprinted(),
                _digest(content),
                prepare_native,
            ],
        )
        return plan
    except (ValueError, OSError) as exc:
        raise cli.AdoptionError("invalid or inaccessible candidate") from exc
