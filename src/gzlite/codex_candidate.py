"""Build the reviewed checkout-local Codex configuration."""

import json
import re
import tempfile
import tomllib
from collections.abc import Callable, Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from gzlite import cli, codex_activation, codex_native

_MODEL_KEYS = {"model", "model_reasoning_effort", "model_verbosity"}
_DEFAULTS = {"gzlite": True, "gz-skills": True, "superpowers": True, "superpowers-backplane": False}
_AMBIGUOUS = "ambiguous Codex setting change, reconcile the project configuration manually"


def _selection(root: Path, content: bytes) -> tuple[codex_native.Binding, dict[str, Any]]:
    """Separate the single managed selection from all other settings."""
    binding = codex_activation.binding(root, content)
    if binding is None:
        raise cli.AdoptionError("missing managed Codex selection")
    settings = tomllib.loads(content.decode())
    del settings["marketplaces"][binding.name]
    plugins = settings.get("plugins")
    if not isinstance(plugins, dict):
        raise cli.AdoptionError("missing Codex activation settings")
    for plugin, enabled in _DEFAULTS.items():
        table = plugins.pop(f"{plugin}@{binding.name}", None)
        if (
            not isinstance(table, dict)
            or set(table) != {"enabled"}
            or table["enabled"] is not enabled
        ):
            raise cli.AdoptionError("conflicting Codex activation, reconcile local choices first")
    for identity, value in plugins.items():
        if identity.partition("@")[0] in _DEFAULTS and (
            not isinstance(value, dict)
            or set(value) != {"enabled"}
            or value["enabled"] is not False
        ):
            raise cli.AdoptionError("conflicting Codex plugin source")
    return binding, settings


def bootstrap(desired: bytes) -> bytes:
    """Permit only the reviewed binding, duplicate suppressions and model preferences."""
    _, settings = _selection(Path("."), desired)
    for key in _MODEL_KEYS:
        if not isinstance(settings.pop(key, ""), str):
            raise cli.AdoptionError(_AMBIGUOUS)
    if (
        settings.pop("marketplaces")
        or any(identity.partition("@")[0] not in _DEFAULTS for identity in settings.pop("plugins"))
        or settings
    ):
        raise cli.AdoptionError("review additional Codex settings locally before bootstrap")
    return desired


def suppress_duplicates(content: bytes, profile: bytes | None) -> bytes:
    """Add local overrides for enabled, inherited alternatives only."""
    plugins = tomllib.loads((profile or b"").decode()).get("plugins", {})
    if not isinstance(plugins, dict):
        raise cli.AdoptionError("invalid Codex profile plugins")
    text = content.decode()
    existing = tomllib.loads(text)["plugins"]
    newline = "\r\n" if "\r\n" in text else "\n"
    for identity, setting in plugins.items():
        if (
            identity not in existing
            and identity.partition("@")[0] in _DEFAULTS
            and re.fullmatch(r"[a-zA-Z0-9_-]+@[a-zA-Z0-9_-]+", identity)
            and isinstance(setting, dict)
            and setting.get("enabled") is True
        ):
            text += f'{newline}[plugins."{identity}"]{newline}enabled = false{newline}'
    return text.encode()


def _move(text: str, old: codex_native.Binding, new: codex_native.Binding) -> str:
    """Edit only explicit managed headers and the selected ref, retaining comments."""
    if old.name == new.name:
        if old.revision != new.revision:
            raise cli.AdoptionError("a published Codex marketplace cannot change its pin")
        return text
    lines = text.splitlines(keepends=True)
    marketplace = False
    for index, line in enumerate(lines):
        if line.lstrip().startswith("["):
            marketplace = False
            try:
                table = tomllib.loads(line)
            except ValueError:
                continue
            marketplace = table == {"marketplaces": {old.name: {}}}
            if marketplace or any(
                table == {"plugins": {f"{plugin}@{old.name}": {}}} for plugin in _DEFAULTS
            ):
                lines[index] = line.replace(old.name, new.name, 1)
        elif marketplace and re.match(r"\s*ref\s*=", line):
            lines[index] = line.replace(old.revision, new.revision, 1)
    return "".join(lines)


def _model(text: str, key: str, before: object, after: object) -> str:
    """Edit a plain quoted top-level model setting, refusing ambiguous syntax."""
    if after is not None and not isinstance(after, str):
        raise cli.AdoptionError(_AMBIGUOUS)
    if before is None:
        newline = "\r\n" if "\r\n" in text else "\n"
        return f"{key} = {json.dumps(after, ensure_ascii=False)}{newline}{text}"
    pattern = rf"""(?m)^([ \t]*{key}[ \t]*=[ \t]*)("[^"\n\\]*"|'[^'\n]*')(?=[ \t]*(?:#|\r?$))"""
    match = re.search(pattern, text)
    if not match:
        raise cli.AdoptionError(_AMBIGUOUS)
    replacement = f"{match[1]}{json.dumps(after, ensure_ascii=False)}" if after is not None else ""
    return text[: match.start()] + replacement + text[match.end() :]


def candidate(base: bytes, local: bytes, desired: bytes) -> bytes:
    """Apply reviewed source changes to the local file, then prove the result by parsing."""
    root = Path(".")
    prior, original = _selection(root, base)
    current, expected = _selection(root, local)
    target, incoming = _selection(root, desired)
    if current.setting != prior.setting or current.name != prior.name:
        raise cli.AdoptionError("local Codex binding changed, reconcile explicitly")
    text = _move(local.decode(), prior, target)
    for key in sorted(original.keys() | incoming.keys()):
        before, after, value = original.get(key), incoming.get(key), expected.get(key)
        # bool and int compare equal in Python but are distinct in TOML.
        if repr(before) == repr(after) or repr(value) == repr(after):
            continue
        if key not in _MODEL_KEYS or repr(value) != repr(before):
            raise cli.AdoptionError("conflicting or unreviewed Codex settings, reconcile locally")
        text = _model(text, key, before, after)
        if after is None:
            del expected[key]
        else:
            expected[key] = after
    result = text.encode()
    actual, remaining = _selection(root, result)
    if actual.setting != target.setting or actual.name != target.name or remaining != expected:
        raise cli.AdoptionError(_AMBIGUOUS)
    return result


@contextmanager
def _native_errors() -> Generator[None]:
    """Keep native output and private settings out of CLI errors."""
    try:
        yield
    except OSError, ValueError, KeyError, TypeError, AttributeError, IndexError:
        raise cli.AdoptionError("could not verify Codex release, trust or installation") from None


def validated_release(
    root: Path, desired: bytes, lock: bytes | None
) -> tuple[codex_native.Binding, dict[str, Any], dict[str, Any]]:
    """Validate a reversible selection without touching the native installation."""
    with _native_errors():
        selected, settings = _selection(root, desired)
        release = cli.require_tagged_release(selected.revision, selected.version)
        codex_activation.check_adopter(selected, lock, release)
        parts = release["components"] + release["starter_plugins"]
        if {part["name"]: part["enabled_by_default"] for part in parts} != _DEFAULTS:
            raise cli.AdoptionError("unsupported Codex release activation")
        return selected, settings, release


@contextmanager
def prepared(
    root: Path, desired: bytes, *, verify_only: bool = False, adopter_lock: bytes | None = None
) -> Generator[Callable[[], None]]:
    """Prepare the selected release and retain the outside control until verification."""
    selected, settings, release = validated_release(root, desired, adopter_lock)
    with tempfile.TemporaryDirectory(prefix="gzlite-control-") as outside:
        with _native_errors():
            suppressions = tuple(
                identity
                for identity in settings["plugins"]
                if identity.partition("@")[0] in _DEFAULTS
                and re.fullmatch(r"[a-zA-Z0-9_-]+@[a-zA-Z0-9_-]+", identity)
            )
            session = codex_native.Preparation(
                selected, Path(outside).resolve(), release=release, suppressions=suppressions
            )
            session.prepare(verify_only=verify_only)

        def verify() -> None:
            with _native_errors():
                session.verify()

        yield verify
