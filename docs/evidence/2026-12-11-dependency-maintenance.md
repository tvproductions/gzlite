# Dependency maintenance — December 11, 2026

The maintainer invoked update mode on `main` at
`21e53c0feab723caa53491aae08c79a5e6ff9064`.
[Governing release scope](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md#selected-0210-scope--dependency-maintenance-and-handoff-routing)

## Updated selections

| Surface | Previous → selected | Official evidence and compatibility |
| --- | --- | --- |
| Ruff | 0.17.6 → 0.17.7 in both baselines | The existing lint and format settings still apply. [Release notes](https://github.com/astral-sh/ruff/releases/tag/0.17.7) |
| ty | 1.3.0 → 1.4.0 in both baselines | ty now calls the unawaited-coroutine rule `unused-coroutine`. The X-Plane negative control still requires the warning and exit status 1. Its uv integration requires at least 0.13.2, within the checkout's floor. [Release notes](https://github.com/astral-sh/ty/releases/tag/1.4.0) |
| Transitive tooling | filelock 4.4.2 → 4.5.0, idna 3.21 → 3.22, virtualenv 21.17.2 → 21.17.3 in both locks | uv refreshed and re-resolved both inventories. The universal all-group trees reported no newer candidates. [filelock](https://pypi.org/project/filelock/4.5.0/) · [idna](https://pypi.org/project/idna/3.22/) · [virtualenv](https://pypi.org/project/virtualenv/21.17.3/) |
| Managed CPython 3.14.11 download | Astral build 20261208 → 20261210 via immutable uv metadata commit `7ee8c4602bcbff0c25d900c4de78f1b4d9b74249` | The new build links the SSL and hash extensions statically on macOS and Linux. Its macOS ARM64, Linux x64, and Windows x64 archive digests match the release assets. [Astral metadata](https://github.com/astral-sh/uv/pull/23696) · [Managed build release](https://github.com/astral-sh/python-build-standalone/releases/tag/20261210) |
| gz-skills | 0.15.1 at `217ae5eca2817b21c7668093929c9848b5ec60d8` → 0.16.0 at `cc58fd8f50b456f5ea2dca385a3d78147f8fd4f5` | The annotated upstream tag peels to the exact pin in the bundle, both marketplaces, OpenCode source config, and packaged resources. [gz-skills release](https://github.com/tvproductions/gz-skills/releases/tag/v0.16.0) |

## Retained selections

| Surface | Verified selection and reason |
| --- | --- |
| CPython | 3.14.11 is the newest N-1 patch. Upstream stable 3.15 is at 3.15.3. Standalone X-Plane uses 3.12.16, the newest patch in its selected family. The actual embedded patch and simulator behavior remain unverified. [CPython releases](https://www.python.org/downloads/) · [XPPython3 release notes](https://xppython3.readthedocs.io/en/latest/changelog.html) |
| uv and uv_build | Stable 0.13.14 in publisher CI, both adopter recipes, and the applicable build-backend pins. The minimum executable remains `>=0.13.5`. [uv](https://github.com/astral-sh/uv/releases/tag/0.13.14) · [uv_build](https://pypi.org/project/uv-build/0.13.14/) |
| Routine tools and verification extra | pre-commit 4.7.0 and PyYAML 6.0.4 matched their current PyPI releases. unittest comes from each managed runtime. [pre-commit](https://pypi.org/project/pre-commit/4.7.0/) · [PyYAML](https://pypi.org/project/PyYAML/6.0.4/) |
| Hygiene tools | The installed and universal dependency inventories include Bandit 1.9.4, complexipy 9.0.0, Cosmic Ray 8.9.0, Coverage.py 7.18.0, deptry 0.25.1, detect-secrets 1.5.0 (standard only), Import Linter 2.17, Interrogate 1.7.0, Lizard 1.26.1, pip-audit 2.10.1, and Vulture 2.16. The declared pins matched PyPI. Complexity qualification remains **DEFERRED / UNKNOWN** for the cognitive metric. [Standard lock](../../uv.lock) · [X-Plane lock](../../baselines/xplane/uv.lock) · [Deferral](../engineering/cognitive-integration.md#starter-wide-qualification-deferral) |
| GitHub Actions | actions/checkout v7.0.1 at `3d3c42e5aac5ba805825da76410c181273ba90b1` and setup-uv v10.4.2 at `36300bab3f61b84e19f32b6bd26b7897f3c7e951` match the latest stable tag commits. The workflows and Dependabot configuration retain their existing scope. [Checkout](https://github.com/actions/checkout/releases/tag/v7.0.1) · [setup-uv](https://github.com/astral-sh/setup-uv/releases/tag/v10.4.2) |
| Other bundled plugins | Superpowers 7.0.2 at `22f0b463e7a5e579904dd6211a520321035526f7` and disabled Backplane 0.4.0 at `0963ecd460cce3219bbb7100bab9c068025871b6` match the latest annotated releases. This is the template publisher. The example package is a local fixture. Native host applications and the simulator plugin are user-managed. [Superpowers](https://github.com/obra/superpowers/releases/tag/v7.0.2) · [Backplane](https://github.com/tvproductions/superpowers-backplane/releases/tag/v0.4.0) |

## Compatibility and verification

- Stable uv 0.13.14 still reports `No download found` for 3.14.11 from an
  empty managed directory with built-in metadata. With the reviewed override,
  a clean macOS ARM64 environment downloaded the new build, synced 77
  packages, and imported `ctypes`, `sqlite3`, and `ssl`. Minimum uv 0.13.5
  also provisioned that build from an empty managed directory. The GZ Lite
  maintainer will revisit the override at the next stable uv release. Linux
  and Windows archive digests matched. Hosted jobs for this candidate remain
  pending.
- Both lock checks passed with uv 0.13.14 and the supported floor, 0.13.5.
  Both `uv sync --locked --all-groups` runs passed, with the verification extra
  selected in the standard project. `uv tree --locked --all-groups
  --universal --outdated` covered both inventories and the standard extra.
- `uv export` generated hashed, exact requirements for all groups in each
  project, excluding local packages. Project-pinned pip-audit 2.10.1 checked
  75 registry requirements per lock against OSV, with zero findings and zero
  skips. pip-audit checked hash presence. uv checked artifact hashes while
  materializing the locked environments.
- The standalone X-Plane baseline verifier passed on 3.12.16 with the
  renamed ty diagnostic and its other negative controls. Catalog validation,
  resource parity, and the local release guard passed. The runtime output,
  package metadata, lock, catalogs, and both starter plugin manifests agree
  on the published development baseline version, 0.20.2.
- `uv run --locked pre-commit run --all-files` passed Ruff check, Ruff format,
  ty, and unittest on the standard managed CPython 3.14.11 environment.
- `uv build --no-sources` built the wheel and source distribution with uv
  0.13.14. `uv run --locked python tools/verify_distribution.py` passed the
  archive, resource, and isolated installed CLI checks on CPython 3.14.11.
- Exact-source review used the tagged 0.16.0 checkout. `gzlite catalog check`
  returned zero findings for the upstream catalog. The changed router and
  handoff skill honor project ownership, `handoff only`, the outgoing commit
  boundary, and separate publication authority. The ADR and maintenance skill
  sources are identical across the two upstream releases. This source review
  applies [ADR-0001](../decisions/ADR-0001-001-qualify-exact-component-combinations.md).
  Fresh host discovery and behavior for the new combination remain pending.
  The live Codex and Claude bindings still select their earlier published
  catalogs. The tracked OpenCode pin is updated, with discovery unverified.
- The dependency changes affect provisioning and development checks. Python
  3.14's `annotationlib` has no new consumer here. `Path.copy` could simplify
  file adapters, but changing symlink, metadata, and recovery behavior needs
  separate review. The 3.12 host scope cannot use these 3.14 APIs.
  [Python 3.14 opportunities](../engineering/python314-opportunities.md) ·
  [Python 3.14 release notes](https://docs.python.org/3.14/whatsnew/3.14.html)
