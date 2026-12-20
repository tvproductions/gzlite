"""Explicit, validated startup configuration for the invented application."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Annotated, Literal, TypedDict, cast

from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict

PREFIX = "EXAMPLE_FOUNDATIONS_"
OWNED = {"schema_version", "message", "repeat", "tags", "output_file", "credential_ref"}


class ConfigurationError(ValueError):
    """Invalid input with a controlled, secret-free diagnostic."""


class Overrides(TypedDict, total=False):
    """Explicit values; omitted keys leave lower-precedence layers intact."""

    message: str
    repeat: int
    tags: tuple[str, ...]
    output_file: str | None


@dataclass(frozen=True)
class Settings:
    """Validated values consumed by the application boundary."""

    message: str
    repeat: int
    tags: tuple[str, ...]
    output_file: Path | None
    credential: str | None = field(repr=False, compare=False, default=None)


@dataclass(frozen=True)
class LoadedSettings:
    """Resolved values and their safe selection/source metadata."""

    settings: Settings
    selected_file: Path
    sources: Mapping[str, str]
    model: ApplicationSettings = field(repr=False)


def checked_path(value: str | Path, base: Path) -> Path:
    """Reject supplied and effective spaced paths before content access."""
    if not str(value) or " " in str(value):
        raise ConfigurationError(
            "path must be nonempty and space-free; select an explicit alternate root"
        )
    path = Path(value)
    if not path.is_absolute():
        path = base / path
    pending = [path.absolute()]
    inspected = set()
    while pending:
        candidate = pending.pop()
        if candidate in inspected:
            continue
        inspected.add(candidate)
        if " " in str(candidate):
            raise ConfigurationError("path contains spaces; select an explicit alternate root")
        for item in (candidate, *candidate.parents):
            if item.is_symlink():
                target = item.readlink()
                pending.append(target if target.is_absolute() else item.parent / target)
    if " " in str(path.absolute()) or " " in str(path.resolve()):
        raise ConfigurationError("resolved path contains spaces; select an explicit alternate root")
    return path.resolve()


def _pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Reject duplicate JSON keys instead of silently taking the last."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ConfigurationError("duplicate settings key")
        result[key] = value
    return result


def _nonfinite(value: str) -> object:
    """Reject JSON spellings that are outside finite contractual data."""
    raise ConfigurationError("nonfinite JSON number")


class ApplicationSettings(BaseSettings):
    """Configuration accepted from the adapter's explicitly selected sources."""

    model_config = SettingsConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)
    message: str = Field(default="Hello example", min_length=1, max_length=1024)
    repeat: int = Field(default=1, strict=True, ge=1, le=3)
    tags: tuple[Annotated[str, Field(min_length=1, max_length=64)], ...] = Field(
        default=(), max_length=8
    )
    output_file: Annotated[str, Field(min_length=1)] | None = None
    credential_ref: Literal["env:EXAMPLE_FOUNDATIONS_TOKEN"] | None = None

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        # The adapter selects one file, normalizes paths and injects only documented values.
        return (init_settings,)


def _valid(values: Mapping[str, object]) -> ApplicationSettings:
    """Validate each supplied layer without echoing rejected values."""
    try:
        return ApplicationSettings.model_validate(values)
    except ValidationError:
        raise ConfigurationError("check the documented configuration fields and types") from None


def _selected_file(
    config_path: str | Path | None, config_root: Path, base: Path, environ: Mapping[str, str]
) -> Path:
    """Resolve the declared selection without fallback after explicit input."""
    root = checked_path(config_root, base)
    if not root.is_dir():
        raise ConfigurationError("config_root must be an existing directory")
    selected = config_path if config_path is not None else environ.get(PREFIX + "CONFIG")
    path = checked_path(selected if selected is not None else root / "settings.json", base)
    if path.name != "settings.json":
        raise ConfigurationError("configuration must select a settings.json file")
    return path


def _read_file(path: Path) -> dict[str, object]:
    """Read bounded UTF-8 JSON and validate the file-owned schema."""
    if not path.is_file():
        raise ConfigurationError("required settings.json must be an existing regular file")
    try:
        with path.open("rb") as stream:
            content = stream.read(65537)
        if len(content) > 65536:
            raise ConfigurationError("settings file exceeds 64 KiB")
        data = json.loads(
            content.decode("utf-8"), object_pairs_hook=_pairs, parse_constant=_nonfinite
        )
    except OSError, UnicodeError, ValueError:
        raise ConfigurationError(
            "selected settings file must be accessible, UTF-8 and valid JSON"
        ) from None
    if not isinstance(data, dict) or set(data) - OWNED:
        raise ConfigurationError("settings must be an object containing only owned keys")
    # The decoder supplies string keys through _pairs. Keep values untrusted.
    settings = cast("dict[str, object]", data)
    if type(settings.get("schema_version")) is not int or settings["schema_version"] != 1:
        raise ConfigurationError("schema_version must be integer 1")
    settings.pop("schema_version")
    return settings


def _apply_environment(
    values: dict[str, object], environ: Mapping[str, str], base: Path
) -> dict[str, str]:
    """Parse documented process inputs while preserving absent/empty semantics."""
    sources = {}
    for key in ("message", "repeat", "tags", "output_file"):
        name = PREFIX + key.upper()
        if name not in environ:
            continue
        text = environ[name]
        if not text:
            raise ConfigurationError(f"{name} must not be empty")
        try:
            value = int(text) if key == "repeat" else json.loads(text) if key == "tags" else text
        except ValueError:
            raise ConfigurationError(f"{name} has an invalid documented value") from None
        values[key] = value
        try:
            _valid(values)
        except ConfigurationError:
            raise ConfigurationError(f"{name} has an invalid documented value") from None
        sources[key] = "environment"
        if key == "output_file":
            checked_path(text, base)
    return sources


def load_settings(
    *,
    config_path: str | Path | None,
    config_root: Path,
    invocation_base: Path,
    environ: Mapping[str, str],
    overrides: Overrides,
) -> LoadedSettings:
    """Select one file, validate every supplied layer and pass finished values."""
    base = checked_path(invocation_base, Path.cwd())
    path = _selected_file(config_path, config_root, base, environ)
    values: dict[str, object] = ApplicationSettings().model_dump()
    sources = {key: "default" for key in values}
    data = _read_file(path)
    values.update(data)
    _valid(values)
    sources.update({key: "file" for key in data})
    output_base = path.parent if "output_file" in data else base
    if values["output_file"] is not None:
        checked_path(str(values["output_file"]), output_base)
    environment_sources = _apply_environment(values, environ, base)
    sources.update(environment_sources)
    if "output_file" in environment_sources:
        output_base = base
    if set(overrides) - {"message", "repeat", "tags", "output_file"}:
        raise ConfigurationError("unknown explicit setting")
    values.update(overrides)
    preferences = _valid(values)
    sources.update({key: "explicit" for key in overrides})
    if "output_file" in overrides:
        output_base = base
    output = (
        checked_path(preferences.output_file, output_base)
        if preferences.output_file is not None
        else None
    )
    if output is not None and (output == path or not output.parent.is_dir()):
        raise ConfigurationError(
            "output must have an existing parent and must not replace settings"
        )
    credential = None
    if preferences.credential_ref is not None:
        credential = environ.get(PREFIX + "TOKEN")
        if not credential:
            raise ConfigurationError("required injected credential is missing or empty")
    return LoadedSettings(
        Settings(
            preferences.message,
            preferences.repeat,
            preferences.tags,
            output,
            credential,
        ),
        path,
        sources,
        preferences,
    )


def check_settings(path: Path) -> ApplicationSettings:
    """Give the verifier the typed result from the real application loader."""
    return load_settings(
        config_path=path,
        config_root=path.parent,
        invocation_base=path.parent,
        environ={},
        overrides={},
    ).model


def safe_diagnostics(loaded: LoadedSettings) -> dict[str, object]:
    """Expose only nonsecret values and winning source labels."""
    settings = loaded.settings
    return {
        "values": {
            "message": settings.message,
            "repeat": settings.repeat,
            "tags": settings.tags,
            "output_file": str(settings.output_file) if settings.output_file else None,
        },
        "sources": {k: v for k, v in loaded.sources.items() if k != "credential_ref"},
    }


def child_environment(
    environ: Mapping[str, str], *, forwarded: Sequence[str] = ()
) -> dict[str, str]:
    """Forward only names explicitly selected by the process owner."""
    return {key: environ[key] for key in forwarded if key in environ}
