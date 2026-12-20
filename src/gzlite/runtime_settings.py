"""Load the publisher's required settings file and documented overrides."""

import os
from collections.abc import Generator, Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
from typing import Literal

from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict

from gzlite.paths import HERE, space_free
from gzlite.settings_document import read_settings_document

CACHE_ENV = "GZLITE_VENDOR_CACHE"
REPOSITORY_ENV = "GZLITE_VENDOR_REPOSITORY"
SOURCE_REPOSITORY = "https://github.com/tvproductions/gz-skills.git"
ENVIRONMENT_FIELDS = {
    "repository": REPOSITORY_ENV,
    "cache": CACHE_ENV,
    "local_app_data": "LOCALAPPDATA",
    "codex_home": "CODEX_HOME",
    "claude_config_dir": "CLAUDE_CONFIG_DIR",
    "opencode_config_dir": "OPENCODE_CONFIG_DIR",
}


class PublisherSettings(BaseSettings):
    """Typed publisher inputs after file and override selection."""

    model_config = SettingsConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)
    schema_version: Literal[1]
    repository: str = Field(min_length=1, repr=False)
    cache: Path | None = None
    local_app_data: Path | None = None
    codex_home: Path = Field(default_factory=lambda: Path.home() / ".codex")
    claude_config_dir: Path = Field(default_factory=lambda: Path.home() / ".claude")
    opencode_config_dir: Path = Field(default_factory=lambda: Path.home() / ".config/opencode")

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (init_settings,)

    def cache_directory(self) -> Path:
        if self.cache is not None:
            return space_free(self.cache)
        if os.name == "nt":
            base = self.local_app_data or Path.home() / "AppData" / "Local"
        else:
            base = Path.home() / ".cache"
        return space_free(base / "gzlite" / "vendor")


_active: ContextVar[PublisherSettings | None] = ContextVar("publisher_settings", default=None)


def _validated(inputs: Mapping[str, object]) -> PublisherSettings:
    try:
        settings = PublisherSettings.model_validate(inputs)
    except ValidationError:
        raise ValueError("settings.json: unsupported publisher settings fields or values") from None
    settings.cache_directory()
    for path in (settings.codex_home, settings.claude_config_dir, settings.opencode_config_dir):
        space_free(path)
    return settings


def publisher_settings(overrides: Mapping[str, object] | None = None) -> PublisherSettings:
    """Use one file and apply documented environment and explicit API values."""
    active = _active.get()
    if active is not None:
        return _validated(active.model_dump() | dict(overrides)) if overrides else active
    selected = os.environ.get("GZLITE_CONFIG")
    path = HERE / "settings.json" if selected is None else Path(selected)
    baseline = check_publisher_file(path)
    environment = {
        field: value
        for field, name in ENVIRONMENT_FIELDS.items()
        if (value := os.environ.get(name))
    }
    return _validated(baseline.model_dump() | environment | dict(overrides or {}))


def check_publisher_file(path: Path) -> PublisherSettings:
    """Validate the publisher file at the boundary shared with application startup."""
    if path.name != "settings.json":
        raise ValueError("publisher configuration must select a settings.json file")
    return _validated(read_settings_document(space_free(path)))


@contextmanager
def configured_publisher() -> Generator[None]:
    """Keep the validated settings stable throughout one CLI invocation."""
    token = _active.set(publisher_settings())
    try:
        yield
    finally:
        _active.reset(token)
