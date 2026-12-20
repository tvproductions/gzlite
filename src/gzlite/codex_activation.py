"""Read checkout-local Codex activation inputs without running the native host."""

import hashlib
import json
import shutil
import subprocess
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from gzlite import cli
from gzlite.codex_native import Binding
from gzlite.gitenv import clean_git_env
from gzlite.native_identity import is_starter_marketplace
from gzlite.paths import BUNDLE_LOCK, space_free
from gzlite.paths import CODEX_SOURCE as SOURCE
from gzlite.releases import SHA, TaggedRelease
from gzlite.runtime_settings import publisher_settings

EFFECTIVE = ".codex/config.toml"


def _settings(content: bytes) -> dict[str, Any]:
    try:
        return tomllib.loads(content.decode("utf-8"))
    except ValueError:
        raise cli.AdoptionError("invalid Codex settings") from None


def binding(root: Path, content: bytes) -> Binding | None:
    """Select a unique immutable starter binding without disclosing unrelated fields."""
    tables = _settings(content).get("marketplaces", {})
    if not isinstance(tables, dict):
        raise cli.AdoptionError("invalid Codex marketplaces")
    names = [key for key in tables if is_starter_marketplace(key)]
    if not names:
        return None
    if len(names) != 1 or not names[0].startswith("gzlite-"):
        raise cli.AdoptionError("ambiguous or unsupported starter marketplace")
    name = names[0]
    setting = tables[name]
    revision = setting.get("ref") if isinstance(setting, dict) else None
    if (
        not isinstance(revision, str)
        or not SHA.fullmatch(revision)
        or setting != {"source_type": "git", "source": cli.ORIGIN, "ref": revision}
    ):
        raise cli.AdoptionError("invalid starter release binding")
    version = name.removeprefix("gzlite-").replace("-", ".")
    return Binding(root, name, version, revision, setting, True)


@dataclass(frozen=True)
class Checkout:
    """Private review inputs. Only the redacted preview is suitable for display."""

    root: Path
    head: str
    source: bytes | None
    local: bytes | None
    base: bytes | None
    desired: Binding | None
    effective: Binding | None
    release: TaggedRelease | None
    trusted: bool | None
    fingerprint: str
    profile_digest: bytes
    adopter_lock: bytes | None
    profile: bytes | None


def _git(root: Path, *args: str, optional: bool = False) -> str:
    result = subprocess.run(
        ["git", "--no-optional-locks", "--no-replace-objects", *args],
        cwd=root,
        env={**clean_git_env(), "GIT_NO_LAZY_FETCH": "1"},
        capture_output=True,
        timeout=15,
    )
    if result.returncode and not (optional and result.returncode == 1):
        raise cli.AdoptionError("could not verify local Git checkout or release")
    output = result.stdout.decode("utf-8")
    return output if args[0] == "show" else output.strip()


def _release(selected: Binding) -> TaggedRelease | None:
    """Verify only material already present in the helper checkout. Wheels have no tags."""
    publisher = cli.HERE
    if not (publisher / ".git").exists():
        return None
    tag = f"v{selected.version}"
    ref = f"refs/tags/{tag}"
    if not _git(publisher, "rev-parse", "-q", "--verify", ref, optional=True):
        return None
    if (
        _git(publisher, "cat-file", "-t", ref) != "tag"
        or _git(publisher, "rev-parse", f"{ref}^{{commit}}") != selected.revision
    ):
        raise cli.AdoptionError("release commit differs from the annotated tag")

    def read(path: str) -> dict[str, Any]:
        data = json.loads(_git(publisher, "show", f"{selected.revision}:{path}"))
        if not isinstance(data, dict):
            raise cli.AdoptionError("invalid release document")
        return data

    data = read("bundle.json")
    if data.get("template_version") != selected.version:
        raise cli.AdoptionError("release version does not match marketplace")
    cli.validate_documents(data, read)
    return TaggedRelease(tag, selected.version, selected.revision, data)


def adoption_path(root: Path) -> str:
    """Allow edits to tracked intent, including review of pending file-only changes."""
    from gzlite.codex_recovery import read_optional

    source = read_optional(cli.check_path(root, SOURCE))
    if source is None and not (root / ".git").exists():
        return EFFECTIVE
    head = _git(root, "rev-parse", "-q", "--verify", "HEAD", optional=True)
    _check_conversion(root, head, source, editing=True)
    if source is None:
        return EFFECTIVE
    cli.check_path(root, EFFECTIVE)
    return SOURCE


def _reject_missing_source(root: Path) -> None:
    """A branch change may remove the source while a checkout remains converted."""
    from gzlite.codex_recovery import read_optional, state_dir

    ignore = cli.check_path(root, ".gitignore")
    rules = ignore.read_bytes().splitlines() if ignore.exists() else []
    marker = {EFFECTIVE.encode(), ("/" + EFFECTIVE).encode()}.intersection(rules)
    if read_optional(state_dir(root) / "applied.toml") is not None or (
        marker
        and _git(root, "rev-parse", "-q", "--verify", "HEAD", optional=True)
        and _git(root, "log", "-1", "--format=%H", "--", SOURCE)
    ):
        raise cli.AdoptionError("missing tracked Codex source; restore it before adoption")


def _check_committed_conversion_file(root: Path, head: str, path: str, value: bytes) -> None:
    if not cli.same_text(value, _git(root, "show", f"{head}:{path}")):
        raise cli.AdoptionError("uncommitted Codex source or ignore rule")
    if _git(root, "rev-parse", f":{path}") != _git(root, "rev-parse", f"{head}:{path}"):
        raise cli.AdoptionError("staged Codex source or ignore rule")


def _check_conversion(
    root: Path, head: str, source: bytes | None, *, editing: bool = False
) -> None:
    tracked = set(_git(root, "ls-files", "--", SOURCE, EFFECTIVE, ".gitignore").splitlines())
    committed = (
        set(
            _git(
                root, "ls-tree", "--name-only", head, "--", SOURCE, EFFECTIVE, ".gitignore"
            ).splitlines()
        )
        if head
        else set()
    )
    if source is None and SOURCE not in tracked | committed:
        if editing:
            _reject_missing_source(root)
        return
    if EFFECTIVE in tracked | committed:
        raise cli.AdoptionError("effective Codex configuration is still tracked")
    if source is None or not {SOURCE, ".gitignore"} <= tracked & committed:
        raise cli.AdoptionError("commit the tracked Codex source and ignore rule before activation")
    for path in (SOURCE, ".gitignore"):
        if path == SOURCE and editing:
            continue
        file = cli.check_path(root, path)
        value = source if path == SOURCE else file.read_bytes()
        _check_committed_conversion_file(root, head, path, value)
    _check_conversion_ignore(root)


def _check_conversion_ignore(root: Path) -> None:
    ignored = _git(root, "check-ignore", "-v", "--", EFFECTIVE, optional=True)
    if not ignored.startswith(".gitignore:") or ignored.partition("\t")[0].split(":")[-1] not in (
        EFFECTIVE,
        "/" + EFFECTIVE,
    ):
        raise cli.AdoptionError("require an exact /.codex/config.toml ignore rule")


def _trust(profile: bytes | None, root: Path) -> bool | None:
    projects = _settings(profile or b"").get("projects")
    entry = projects.get(str(root)) if isinstance(projects, dict) else None
    if isinstance(entry, dict) and "trust_level" in entry:
        return bool(entry["trust_level"] == "trusted")
    return None


def check_adopter(selected: Binding, lock: bytes | None, release: dict[str, Any] | None) -> None:
    """Check recorded provenance even when the published catalog is unavailable offline."""
    if lock is None:
        return
    record = json.loads(lock)
    expected = {
        "repository": cli.ORIGIN,
        "version": selected.version,
        "revision": selected.revision,
    }
    if (
        not isinstance(record, dict)
        or record.get("schema_version") != 1
        or record.get("starter") != expected
    ):
        raise cli.AdoptionError("Codex selection differs from the adopter lock")
    components = record.get("components")
    cli._component_pins(components)
    if release is not None and components != release["components"]:
        raise cli.AdoptionError("Codex release components differ from the adopter lock")


def _checkout_fingerprint(*inputs: Path | str | bytes | None) -> str:
    digest = hashlib.sha256()
    for item in inputs:
        value = item if isinstance(item, bytes) else str(item).encode()
        digest.update(b"-" if item is None else hashlib.sha256(value).digest())
    return digest.hexdigest()


def inspect_checkout(root: Path, *, recovery_mode: bool = False) -> Checkout:
    """Capture all review inputs from this worktree and Codex profile."""
    from gzlite.codex_recovery import read_optional, state_dir

    root = space_free(root).resolve(strict=True)
    if Path(_git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise cli.AdoptionError("specify the project Git root")
    head = _git(root, "rev-parse", "-q", "--verify", "HEAD", optional=True)
    source = read_optional(cli.check_path(root, SOURCE))
    local = read_optional(cli.check_path(root, EFFECTIVE))
    _check_conversion(root, head, source)
    directory = state_dir(root)
    base = read_optional(directory / "applied.toml")
    prior = read_optional(directory / "prior.json")
    home = publisher_settings().codex_home.resolve()
    profile = read_optional(home / "config.toml")
    effective = binding(root, local or b"")
    # Recovery fingerprints incoming bytes but must not depend on a usable new pin.
    desired = effective if source is None or recovery_mode else binding(root, source)
    if source is not None and desired is None and not recovery_mode:
        raise cli.AdoptionError("missing starter marketplace in Codex source")
    release = _release(desired) if desired and not recovery_mode else None
    lock = None
    if desired and not recovery_mode:
        lock = read_optional(cli.check_path(root, BUNDLE_LOCK))
        check_adopter(desired, lock, release.bundle if release else None)
    return Checkout(
        root,
        head,
        source,
        local,
        base,
        desired,
        effective,
        release,
        _trust(profile, root),
        _checkout_fingerprint(root, head, source, local, base, prior, home, profile, lock),
        hashlib.sha256(str(home).encode() + b"\0" + (profile or b"")).digest(),
        lock,
        profile,
    )


def _pin(selected: Binding | None, content: bytes | None) -> dict[str, object] | None:
    if selected is None:
        return None
    plugins = _settings(content or b"").get("plugins", {})
    enabled: dict[str, bool | None] = {}
    for name in ("gzlite", "superpowers", "gz-skills", "superpowers-backplane"):
        plugin = plugins.get(f"{name}@{selected.name}") if isinstance(plugins, dict) else None
        flag = plugin.get("enabled") if isinstance(plugin, dict) else None
        enabled[name] = flag if isinstance(flag, bool) else None
    return {
        "marketplace": selected.name,
        "revision": selected.revision,
        "version": selected.version,
        "enabled": enabled,
    }


def _shared_changes(base: bytes, source: bytes, local: bytes | None) -> list[str]:
    """Describe incoming shared settings that differ from the local values."""
    changes = []
    before = _settings(base)
    incoming = _settings(source)
    actual = _settings(local or b"")
    for key in ("model", "model_reasoning_effort", "model_verbosity"):
        if before.get(key) == incoming.get(key) or actual.get(key) == incoming.get(key):
            continue
        action = "remove" if key not in incoming else "change" if key in actual else "add"
        changes.append(f"{action} {key}")
    return changes


def _binding_drift(
    checkout: Checkout, desired: dict[str, object] | None, effective: dict[str, object] | None
) -> tuple[str, str, list[str], list[str]]:
    if checkout.source is None:
        mode = "empty" if checkout.local is None else "legacy"
        return mode, mode, ["no tracked activation source"], []
    reasons = []
    changes = []
    status = "current"
    if desired != effective:
        status = "stale" if effective else "missing"
        changes.append(
            "replace marketplace and plugin bindings"
            if effective
            else "bootstrap local configuration"
        )
        reasons.append("local binding differs from source")
    if checkout.base is not None and checkout.base != checkout.source:
        shared = _shared_changes(checkout.base, checkout.source, checkout.local)
        changes.extend(shared)
        if shared and status == "current":
            status = "stale"
            reasons.append("shared settings differ from source")
    return "converted", status, reasons, changes


def preview(root: Path) -> dict[str, object]:
    """Report pin drift without refreshing snapshots or claiming discovery."""
    from gzlite.codex_recovery import pending

    checkout = inspect_checkout(root)
    desired = _pin(checkout.desired, checkout.source or checkout.local)
    effective = _pin(checkout.effective, checkout.local)
    mode, status, reasons, changes = _binding_drift(checkout, desired, effective)
    if pending(checkout.root):
        reasons.append("interrupted activation requires recovery")
    if desired and not checkout.release:
        reasons.append("release unavailable for offline verification")
    if not checkout.trusted:
        reasons.append("project trust unverified")
    reasons.append("discovery unobserved" if shutil.which("codex") else "Codex CLI unavailable")
    return {
        "mode": mode,
        "status": status,
        "desired": desired,
        "effective": effective,
        "release": "local-tag" if checkout.release else "unknown",
        "observed": "unknown",
        "pending": reasons,
        "changes": changes,
        "fingerprint": checkout.fingerprint,
    }
