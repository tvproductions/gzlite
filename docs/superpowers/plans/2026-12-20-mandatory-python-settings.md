# Mandatory Python Settings Implementation Plan

> Use the Superpowers executing-plans workflow. Each step records its check.

**Goal.** Make typed settings a verifiable publisher and adopter requirement.

**Architecture.** Resolve operator inputs at the owned configuration boundary
and inject validated values. Read release identity from the existing tagged
release records. Preserve native host, tool and project authorities.

**Sources.** [Requirements](../../requirements/2026-12-20-mandatory-python-settings.md),
[ADR-0020](../../decisions/ADR-0020-001-require-typed-python-settings.md), and
[Pydantic Settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/).

## Verification order

- [x] Use the verified published tag to build history. In `test_history.py`
  prove a tagged abandoned candidate and later release stay out of the
  selected snapshot. Exercise `freshen` from `v0.28.2` with a local rule.
- [x] Declare and lock the settings dependencies in the publisher and
  worked application. In `test_vendor.py` verify explicit inputs outrank
  environment and invalid configuration is rejected before a clone. Move
  vendor and native input decoding into `src/gzlite/runtime_settings.py`.
- [x] Use Pydantic Settings to validate the worked application's existing
  file, environment and CLI inputs. Preserve source-relative paths, unknown
  key rejection, safe error messages and installed consumer types. Use the
  existing application tests and add schema-level regression coverage.
- [x] Make the requirement executable through generated instructions and the
  adoption/release acceptance procedure. Keep one typed settings boundary per
  configuring product. Preserve separate host and project-owned records.
- [x] Verify the managed fragment and release history, check the locked package
  metadata, run focused checks plus the full integration gate once, and exercise
  the wheel and migrated adopter outside the source checkout. Record host gaps.

## Require runtime settings conformance

- [x] Prove strict JSON reading rejects missing, invalid and ambiguous input.
- [x] Load the publisher's file before effects. Package and inspect the default
  file. Verify that an invalid explicit file fails before applying overrides.
- [x] Use the same adopter settings gate from `gzl verify` and the standalone
  command. Exercise missing files, missing dependencies, unbound loaders,
  invalid application settings, and a conforming loader in the locked runtime.
- [x] Make the worked project use the required file. Verify the revised
  bootstrap and first-source transition then update adopter guidance.
