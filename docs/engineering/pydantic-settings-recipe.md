# Opt-in settings for a Python CLI

Use this pattern when an adopter CLI needs typed invocation preferences from
flags, environment variables, and an explicitly selected TOML file. Pydantic
Settings is an application dependency when the adopter selects this recipe.
Declare and lock it in that project. For a small number of settings,
`argparse`, `tomllib`, and explicit validation give the same ordering with
fewer dependencies. [Project configuration](../project-configuration.md) ·
[Pydantic Settings source customization](https://pydantic.dev/docs/validation/latest/concepts/pydantic_settings/#customise-settings-sources)

The notebook CLI chooses a worker limit. Explicit flags take precedence over
`NOTEBOOK_` environment variables, then the selected profile, then model defaults.
Omitting a flag leaves the environment or profile value available. The CLI
does not search for a profile or load dotenv and secret-file sources. Read
compatibility, approval, and verification policy separately from the
application's authoritative project files. The preference model has no policy
fields.

```python
from argparse import ArgumentParser, SUPPRESS
from pathlib import Path

from pydantic import Field
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    TomlConfigSettingsSource,
)

class Preferences(BaseSettings):
    workers: int = Field(default=2, ge=1, le=16)
    model_config = SettingsConfigDict(env_prefix="NOTEBOOK_")

def load_preferences(arguments: list[str]) -> Preferences:
    parser = ArgumentParser(argument_default=SUPPRESS)
    parser.add_argument("--profile", type=Path)
    parser.add_argument("--workers", type=int)
    overrides = vars(parser.parse_args(arguments))
    profile = overrides.pop("profile", None)
    if profile is not None and not profile.is_file():
        parser.error("the selected profile must be a readable file")

    class InvocationPreferences(Preferences):
        @classmethod
        def settings_customise_sources(
            cls,
            settings_cls: type[BaseSettings],
            init_settings: PydanticBaseSettingsSource,
            env_settings: PydanticBaseSettingsSource,
            dotenv_settings: PydanticBaseSettingsSource,
            file_secret_settings: PydanticBaseSettingsSource,
        ) -> tuple[PydanticBaseSettingsSource, ...]:
            sources = (init_settings, env_settings)
            if profile is None:
                return sources
            return (*sources, TomlConfigSettingsSource(settings_cls, toml_file=profile))

    return InvocationPreferences(**overrides)
```

Use a standard-library unittest suite to exercise omitted and explicit flags,
prefixed environment values, the selected profile, and defaults. Check that
invalid values raise a validation error. A profile containing an unknown
policy key fails validation. Prefixed environment variables that match no
preference field leave the preference model unchanged. A profile may contain
`workers = 3`, and the valid worker range remains 1 through 16 for every source.

The invented fixture passed these controls on managed CPython 3.14.11 with
locked Pydantic Settings 2.16.4. The starter's runtime remains dependency-free.
[Backlog issue](https://github.com/tvproductions/gzlite/issues/15)
