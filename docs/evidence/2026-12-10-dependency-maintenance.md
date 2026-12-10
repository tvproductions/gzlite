# Dependency maintenance and 0.20.1 patch acceptance — December 10, 2026

The maintainer authorized the dependency refresh and acceptance for the
**0.20.0 → 0.20.1 patch** on December 10. Published `v0.20.0` resolves to
`f96c1af578ea826b1eb9cb60d5d136af9e44d00f`. The candidate continues the managed
CPython 3.14.11 upgrade and adopter CI checksum correction from `ce947fe`.
Preparatory commits retain the 0.20.0 version mirrors and the Unreleased
changelog. Publication requires separate authorization.
[Pending scope](../../ROADMAP.md#pending-0201-scope--managed-runtime-and-lock-maintenance) ·
[December 9 maintenance](2026-12-09-dependency-maintenance.md)

## Selections and checks

| Both locks | Previous | Selected stable release |
| --- | --- | --- |
| virtualenv | 21.17.0 | [21.17.2](https://pypi.org/project/virtualenv/21.17.2/) |
| distlib | 0.4.4 | [0.4.5](https://pypi.org/project/distlib/0.4.5/) |
| filelock | 4.4.1 | [4.4.2](https://pypi.org/project/filelock/4.4.2/) |
| pip | 26.3 | [26.3.1](https://pypi.org/project/pip/26.3.1/) |

- uv 0.13.13 regenerated and checked both locks. Both all-group environments
  synchronized and `uv tree --locked --outdated --all-groups` reported no newer
  releases. The standard lock SHA-256 is
  `043361195d909da48e1161a0731a41b75f073eb522d3a4121ca1ab7a9f960194`.
  The standalone X-Plane lock SHA-256 is
  `59195122b188b707b95425ffdf290e6d62531397a085fd8ce1991a6cffbe9492`.
- The standard baseline uses managed CPython 3.14.11. The standalone X-Plane
  verifier passed on managed CPython 3.12.16. The supported uv floor remains
  `>=0.13.5`, and uv_build remains `0.13.13`. Ruff 0.17.6, ty 1.3.0,
  pre-commit 4.7.0, setup-uv 10.4.2 and checkout 7.0.1 match the December 10
  official release checks. The bundle still selects Superpowers 7.0.2,
  gz-skills 0.15.1 and deferred Backplane 0.4.0 at the same exact revisions.
  [Bundle](../../bundle.json) · [uv](https://github.com/astral-sh/uv/releases/tag/0.13.13) ·
  [CPython downloads](https://www.python.org/downloads/)
- Stable uv 0.13.13 returned `No download found` for 3.14.11 with its built-in
  catalog on macOS ARM64. The archive checksum matched the adopter recipe, and
  the same executable provisioned 3.14.11 from Astral's pinned metadata in an
  empty install directory. uv warned about the dynamic library install name.
  A fresh environment installed the locked groups and loaded `ctypes`,
  `sqlite3` and `ssl`. The GZ Lite maintainer will recheck the built-in catalog
  at the next uv update and remove the override once clean provisioning passes.
  [Managed build](https://github.com/astral-sh/python-build-standalone/releases/tag/20261208) ·
  [Provisioning guidance](../project-configuration.md#provision-managed-cpython-31411)
- Both environments ran locked pip 26.3.1. virtualenv 21.17.2 created fresh
  environments and ran the bundled pip 26.3 seed on both interpreters. pip-audit
  2.10.1 reported zero known OSV vulnerabilities across 75 hashed registry
  requirements per lock. The exports excluded the local projects. OSV checked
  hash presence, and uv verified downloaded artifact hashes during sync.

## Release analysis and limits

- All 43 checker tests passed. Ruff C901 and the Lizard contract passed across
  `src`, `tests` and `tools/engineering`. Lizard measured 1,164 functions with a
  maximum of 20 and zero violations. deptry and Import Linter passed. Cosmic Ray
  8.9.0 reproduced two genuine kills and two survivors and passed its worker
  outcome controls on CPython 3.14.11.
- On `src`, Interrogate still returns failure at 69.6% against 80%. Vulture
  reports 11 existing candidates. Bandit reports 50 low findings and the
  existing B506 finding in the verifier's YAML loader. The lock refresh leaves
  that reviewed loader unchanged. Cognitive measurement remains **DEFERRED /
  UNKNOWN** at ceiling 15. [Prior findings](2026-12-08-0.20.0-preparation.md#local-results)
- The publisher workflow and adopter recipe runs provide separate evidence.
  The [handoff](../handoffs/2026-12-10-gzlite-0.20.1-maintenance-handoff.md)
  gives the exact-commit publisher query. Embedded XPPython3 and ordinary Codex
  Desktop cold start remain unverified. Backplane remains disabled.
