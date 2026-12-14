# Dependency maintenance — December 3, 2026

The maintainer invoked update mode on `main` at
`5e984675a40826bcb4a97cb00fb58741617e6e5b`. Published `v0.19.0` at
`300fdf596d9109bc78a12272b458358e31162a9f` is the baseline for the selected
0.19.1 maintenance patch. The published version stays in the build and catalog
mirrors until the release commit. The maintainer later included this work in
0.20.0. [Current release scope](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md#selected-0200-scope--codex-migration-readiness) ·
[Published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.19.0)

## Selections and compatibility

| Surface | Selection after the update | Evidence and disposition |
| --- | --- | --- |
| Both Python dependency locks | ty 1.0.0 → **1.1.0** | Checked all 76 distinct registry packages for stable releases with unyanked files. Ty was the only gap. Its release improves diagnostics, type inference and performance. Both baselines retain the existing strict ty settings. [PyPI](https://pypi.org/project/ty/1.1.0/) · [ty release](https://github.com/astral-sh/ty/releases/tag/1.1.0) |
| Publisher CI | setup-uv v10.4.1 → **v10.4.2** at `36300bab3f61b84e19f32b6bd26b7897f3c7e951`; checkout v7.0.1 retained at `3d3c42e5aac5ba805825da76410c181273ba90b1` | The setup-uv patch fixes mirror selection for the version manifest and refreshes known checksums. All three jobs keep their existing uv, Python and cache settings. The adopter workflows provision uv directly and carry no setup-uv pin. [setup-uv release](https://github.com/astral-sh/setup-uv/releases/tag/v10.4.2) · [checkout release](https://github.com/actions/checkout/releases/tag/v7.0.1) |
| Managed CPython | **3.14.10** (`>=3.14,<3.15`), standalone X-Plane **3.12.16** (`>=3.12,<3.13`) | The official release index still lists these as the newest patches in the approved N-1 and XPPython3 families. XPPython3 4.8.0 documentation still describes an embedded 3.12 interpreter. Its actual embedded patch and simulator behavior remain unverified. [CPython release index](https://www.python.org/ftp/python/) · [XPPython3 installation](https://xppython3.readthedocs.io/en/latest/usage/installation_plugin.html) |
| uv and uv_build | CI, adopter recipe archives and build backend **0.13.12**; uv floor **`>=0.13.5`** | The executable and backend match the latest stable releases. Resolution used uv 0.13.12 via `uv tool run`; the installed launcher reported 0.13.9 and satisfies the checkout floor. [uv release](https://github.com/astral-sh/uv/releases/tag/0.13.12) · [uv-build release](https://pypi.org/project/uv-build/0.13.12/) |
| Bundled components | Superpowers **7.0.2** at `22f0b463e7a5e579904dd6211a520321035526f7`, gz-skills **0.15.1** at `217ae5eca2817b21c7668093929c9848b5ec60d8`, Backplane **0.4.0** at `0963ecd460cce3219bbb7100bab9c068025871b6` | Latest stable release tags peel to the bundle revisions. Backplane stays disabled and its qualification remains pending. [Bundle](../../bundle.json) · [Superpowers](https://github.com/obra/superpowers/releases/tag/v7.0.2) · [gz-skills](https://github.com/tvproductions/gz-skills/releases/tag/v0.15.1) · [Backplane](https://github.com/tvproductions/superpowers-backplane/releases/tag/v0.4.0) |

The example package uses the same current uv_build backend. Cohesion remains
adopter-owned. The publisher does not adopt its own template. Its Codex and
Claude bindings select the released 0.18.2 and 0.16.0 catalogs respectively,
and OpenCode selects the current component SHAs directly. The handoff assigns
publisher rebinding and native activation separate authorization. Fresh local
Codex discovery was unverified at `5e98467` when the pinned marketplace
snapshot could not load. Claude, OpenCode and Backplane were outside the host
checks for this maintenance pass. [Publisher handoff](../handoffs/2026-12-03-gzlite-0.19.0-post-release-handoff.md#next-decision)

Python 3.14's `Executor.map(buffersize=…)` can limit outstanding work in a
future bulk operation. Current verification orchestrates bounded subprocesses.
Changing it to use an executor would introduce shutdown and failure-ordering
decisions with no measured benefit here. `Path.copy` and `Path.move` could
simplify ordinary file operations, but records recovery relies on explicit
exclusive writes, replacement, and recovery checks. This pin refresh keeps
those adapters and their rollback semantics. The XPPython3 reference stays on
the 3.12 tool environment. [Python 3.14 release notes](https://docs.python.org/3.14/whatsnew/3.14.html)

## Verification

- Resolved each lock with `uv lock --upgrade-package ty`. Both `uv lock --check`
  and `uv tree --locked --outdated --all-groups` passed. A parsed comparison
  against `5e98467` found only the ty package record and its exact development
  requirement changed. The standard lock SHA-256 is
  `b31c18e3db541df435f6482ccd6fad03387f08836a2d09bceac505d405cb5dd0`.
  The standalone X-Plane lock SHA-256 is
  `b901b8ae86ee2b19268f2045afaa729fefe3d92bd2a2cfc7b9f5f74754e6179e`.
- On managed Python 3.14.10 with uv 0.13.12, locked sync, all four hooks via
  `uv run --locked pre-commit run --all-files`, catalog validation, packaged
  resource parity, and the release guard passed. `uv build --no-sources`
  produced the wheel and source archive. `uv run --locked python
  tools/verify_distribution.py` passed the archive and isolated installed CLI
  checks. The runtime, bundle, package, lock and both catalog and manifest
  mirrors still agree at 0.19.0.
- On managed Python 3.12.16 with uv 0.13.12, locked sync and
  `uv run --locked python ../../tools/verify_xplane_baseline.py` passed,
  including the strict ty positive and negative controls. Both environments
  reported ty 1.1.0. The three publisher jobs use the official setup-uv
  revision and inputs supported by its action manifest. The workflow SHA-256
  is `ee107a8ccf2d2604e937be4639bdb52126eda52fd2add4932f3acec99046cd1b`.
  Hosted execution of this candidate is pending.
- pip-audit 2.10.1 queried OSV on 75 exact, hashed registry requirements per
  baseline and reported zero known vulnerabilities. The exports included all
  applicable groups and extras and excluded local packages. OSV checked the
  supplied package versions and required hash presence without validating
  distribution bytes. Export SHA-256 values were
  `00338d7161736254934be8a8578cabd6b5f60b80bdb344cac4834d83c8e9d01d`
  for standard and
  `1b8d356f82b7d28b48abb1153bdb40ad42069b82690cf51cc47d57b767d3342f`
  for standalone X-Plane. [OSV](https://osv.dev/)
- All 43 checker CLI tests passed. Ruff C901 and Lizard passed across `src`,
  `tests` and `tools/engineering`. Lizard measured 1,126 functions, with a
  maximum of 20 and zero violations. The unqualified complexipy probe exited
  1 and reported 37 raw entries above 15 on the same unchanged source scope.
  Cognitive measurement stays **DEFERRED / UNKNOWN**, ceiling 15. The released
  source's historical Interrogate shortfall was 68.2% against 80%.
  [Cognitive deferral](../engineering/cognitive-integration.md#starter-wide-qualification-deferral) ·
  [Published preflight](2026-12-03-0.19.0-preparation.md#verification-and-limits)
