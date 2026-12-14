# Dependency maintenance — December 14, 2026

## Maintenance scope

The maintainer requested update mode on `main` at
`d5102859b115e911fec745c5e7037f43648ad104`. This checkout maintenance refreshes
two transitive development dependencies in both independent Python locks.
The work is unassigned to a release. The publisher version is **0.25.0**,
published at `85e4d3195b6a962c2ea8508da321b228c9ef44d6`.
[Published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.25.0) ·
[Versioning policy](../versioning.md#required-version-decision-procedure)

## Updated selections

| Dependency | Previous → selected | Compatibility and owning consumers |
| --- | --- | --- |
| `platformdirs` | 4.14.10 → 4.15.0 | Python ≥3.11 covers both baselines. The release tightens invalid filename handling and fixes runtime-directory lookup. This transitive dependency serves virtualenv and pip-audit. [PyPI](https://pypi.org/project/platformdirs/4.15.0/) · [Release notes](https://github.com/tox-dev/platformdirs/releases/tag/4.15.0) |
| `python-discovery` | 1.9.12 → 1.9.13 | Python ≥3.9 covers both baselines. The virtualenv dependency fixes cached interpreter selection across different builds of the same CPython version. [PyPI](https://pypi.org/project/python-discovery/1.9.13/) · [Tagged history](https://github.com/tox-dev/python-discovery/blob/bb3e189d80efe932f100c79654477c9c9587fe49/docs/changelog.rst) |

The published PyPI inventories and uv universal outdated trees covered 75
registry packages per lock, including the standard verification extra in its
hashed export. The root and example build backend and the X-Plane tooling pin
remain on uv_build 0.13.15. CI and the adopter recipes select uv 0.13.15 with
an executable floor of `>=0.13.5`. The maintenance executable was the official
macOS ARM64 uv 0.13.15 archive, checked against Astral's published SHA-256.
[Standard lock](../../uv.lock) · [X-Plane lock](../../baselines/xplane/uv.lock) ·
[uv](https://github.com/astral-sh/uv/releases/tag/0.13.15) · [uv_build](https://pypi.org/project/uv-build/0.13.15/)

## Retained selections and limits

- The selected CPython patches remain 3.14.11 for the N-1 baseline and 3.12.16
  for standalone X-Plane tooling. Upstream stable 3.15 is at 3.15.3. The
  selected uv catalog provisioned both Astral 20261211 builds from an empty
  directory. The actual embedded interpreter and simulator integration remain
  unverified. [CPython releases](https://www.python.org/downloads/) ·
  [Astral build](https://github.com/astral-sh/python-build-standalone/releases/tag/20261211) ·
  [XPPython3 installation](https://xppython3.readthedocs.io/en/latest/usage/installation_plugin.html)
- The workflow pins match checkout 7.0.1, setup-uv 10.4.2, and the Codex CLI
  qualification package 0.177.4. The bundle and OpenCode source configuration
  retain current Superpowers 7.1.0 and gz-skills 0.16.3. The bundle retains
  Backplane 0.4.0 with activation disabled. The live Codex and Claude bindings
  use older, separately qualified catalog selections. Rebinding requires its
  own native preparation and activation authority. Discovery of the published
  0.25.0 catalog remains open. [Checkout](https://github.com/actions/checkout/releases/tag/v7.0.1) ·
  [setup-uv](https://github.com/astral-sh/setup-uv/releases/tag/v10.4.2) ·
  [Codex release](https://github.com/openai/codex/releases/tag/rust-v0.177.4) ·
  [Bundle](../../bundle.json) · [Native bindings](../structure.md#native-development-skills)
- Retain the current Python APIs. These lock changes add no consumer for
  `annotationlib`, bounded executor submission or structured templates. A
  future `Path.copy()` substitution needs symlink, metadata and recovery
  evidence. The 3.14-only APIs are unavailable to the 3.12 baseline.
  Cognitive measurement stays **DEFERRED / UNKNOWN** at ceiling 15.
  [Python 3.14 release notes](https://docs.python.org/3.14/whatsnew/3.14.html) ·
  [Opportunity review](../engineering/python314-opportunities.md) ·
  [Cognitive deferral](../engineering/cognitive-integration.md#starter-wide-qualification-deferral)

## Verification

- uv 0.13.15 regenerated both locks. The diff is limited to the two package
  records in each lock. Both passed `uv lock --check` with the maintenance
  executable and with the supported local uv 0.13.9. Both universal outdated
  trees reported zero newer candidates. The updated artifact hashes match the
  version-specific PyPI metadata.
- Both all-group `uv sync --locked` runs passed on their selected patches.
  The standard run included the verification extra. Installed metadata matched
  both updated pins, and virtualenv created disposable environments with both
  exact managed runtimes. The standalone X-Plane verifier passed its positive
  and negative controls on 3.12.16.
- After the separate [gz-mindload integration](2026-12-14-gz-mindload-qualification.md),
  the sync candidate passed both lock checks and all-group syncs again. The
  standalone X-Plane verifier passed, and fresh OSV audits returned zero known
  advisories and zero skips for 80 standard and 75 standalone packages.
- The full `uv run --locked pre-commit run --all-files --verbose` gate passed
  Ruff check, Ruff format, ty, and unittest on managed CPython 3.14.11. Unittest
  reported 526 tests with two skips and no failures.
- The project-pinned pip-audit checked each hashed export against OSV. Each
  covered 75 registry packages with zero known advisories and zero skips.
  pip-audit verified hash presence in the export. uv verified package artifacts
  against the lock hashes while synchronizing both environments.
  [OSV API](https://google.github.io/osv.dev/api/)
- `gzlite validate`, `tools/package_resources.py --check`, and the published
  release guard passed. The bundle, both plugin manifests, project metadata,
  and the runtime output agree on 0.25.0.
- `uv build --no-sources` and `tools/verify_distribution.py` passed on the
  refreshed locks in a disposable checkout. The source distribution contains
  both refreshed locks byte for byte. The wheel resource and isolated installed
  CLI checks passed.
