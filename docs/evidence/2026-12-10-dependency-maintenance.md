# Dependency maintenance and 0.20.1 patch acceptance — December 10, 2026

The maintainer authorized the dependency refresh and acceptance for the
**0.20.0 → 0.20.1 patch** on December 10. Published `v0.20.0` resolves to
`f96c1af578ea826b1eb9cb60d5d136af9e44d00f`. The candidate continues the managed
CPython 3.14.11 upgrade and adopter CI checksum correction from `ce947fe`.
Preparatory commits retain the 0.20.0 version mirrors and the Unreleased
changelog. Publication requires separate authorization.
[Pending scope](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md#pending-0201-scope--managed-runtime-and-lock-maintenance) ·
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
  requirements per lock. The exports excluded the local projects. pip-audit
  required hashes in the exports, and uv verified downloaded artifact hashes
  during sync.

## Patch acceptance

Candidate `56e8c8438ff48a5e9a5cce4ad4b5a7b0a726b69d` passed the local starter
gate. The four-hook run on a stable index passed with 442 tests and two
platform skips. Catalog validation, wheel resource parity, both distribution
builds, isolated installed CLI checks and release integrity also passed.
All three Linux publisher jobs passed on the exact candidate.
[Publisher CI](https://github.com/tvproductions/gzlite/actions/runs/48562462927)

The private adopter fixture used the two recipes byte for byte from the same
source commit. It installed a wheel built from that commit's Git archive, with
SHA-256 `b33144e31682b6f34a4467a91673fbe78b26a362805306494e570d4cf5c2ab08`.
All four jobs downloaded and installed managed CPython 3.14.11 using the
recipe's checksum-verified uv 0.13.13, ran the verifier and passed pre-commit.
The run IDs identify the private logs for authorized readers.

| Recipe | Fixture commit | Run ID | Runners |
| --- | --- | --- | --- |
| macOS and Windows | `7a8e63780d222124ae7e2d2c0204ad3103ce8017` | `48560757962` | macOS ARM64 and Windows x64 |
| macOS and Linux | `f238759e354d5c496b08d450d79a8426df3f13e5` | `48560758433` | macOS ARM64 and Linux x64 |

## Release analysis and limits

- All 43 checker tests passed. Ruff C901 and the Lizard contract passed across
  `src`, `tests` and `tools/engineering`. Lizard measured 1,164 functions with a
  maximum of 20 and zero violations. deptry and Import Linter passed. Cosmic Ray
  8.9.0 reproduced two genuine kills and two survivors and passed its worker
  outcome controls on CPython 3.14.11.
- Coverage.py measured 72.0% statement coverage, 61.3% branch coverage and
  69.1% combined for the in-process `gzlite` suite. The run completed 442 tests
  with two platform skips.
- On `src`, Interrogate still returns failure at 69.6% against 80%. Vulture
  reports 11 existing candidates. Bandit reports 50 low findings and the
  existing B506 finding in the verifier's YAML loader. The lock refresh leaves
  that reviewed loader unchanged. Cognitive measurement remains **DEFERRED /
  UNKNOWN** at ceiling 15. [Prior findings](2026-12-08-0.20.0-preparation.md#local-results)
- Embedded XPPython3 and ordinary Codex Desktop cold start remain unverified.
  Backplane remains disabled. The accepted patch is unpublished.
