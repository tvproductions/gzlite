# Publisher maintenance and catalog qualification — December 28, 2026

## Scope and version

The maintainer requested the four outstanding Python updates and alignment of
the publisher's older binding after the [publication handoff](../handoffs/2026-12-24-152442Z-gzlite-0.31.1-publication-handoff.md).
The [published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.31.1)
and peeled tag agree at `6c3109f1c37d4c7b87ddb792013d8d6f042a122d`.
The [version decision](../versioning.md#required-version-decision-procedure)
retains **0.31.1**. On December 28 the maintainer clarified that dependency
updates alone do not warrant a patch. The publisher binding and routine
history refresh introduce no independent defect correction or clarification.
Carry this work into the next qualifying scope. No release target is selected.

Reviewed GZ Go Lite's [parity map](https://github.com/tvproductions/gzglite/blob/48b78603fb619ee22e9432826cf1ff1e1bdf2df8/docs/feature-parity.md).
Python tools and locks are tier-specific. The Go publisher owns its own
marketplace identity and qualification. No shared CLI or state format changes.

## Dependency checks

Compared all three locks and the build pin with PyPI. The four changes among
85 names were applied with uv 0.14.0 and checked on managed CPython 3.14.11
and the standalone 3.12.16 X-Plane baseline.

| Package | Previous | Selected | Consumers |
| --- | --- | --- | --- |
| [annotated-types](https://pypi.org/project/annotated-types/0.9.0/) | 0.8.0 | 0.9.0 | Publisher via Pydantic |
| [python-dotenv](https://pypi.org/project/python-dotenv/1.2.5/) | 1.2.4 | 1.2.5 | Publisher via Pydantic Settings |
| [cosmic-ray](https://pypi.org/project/cosmic-ray/8.10.0/) | 8.9.0 | 8.10.0 | Publisher and X-Plane hygiene |
| [coverage](https://pypi.org/project/coverage/7.18.1/) | 7.18.0 | 7.18.1 | All three locks and installed verification fixture |

The existing Python 3.14 settings and unittest consumers exercised the
upgrades without a source migration. The embedded host owns its interpreter.
All groups, the verification extra and workspace members synced locked.
Three upgrade dry runs produced no changes. Locked uv audits and pip-audit
on hashed registry exports (83 publisher, 76 X-Plane, 20 workspace entries,
excluding local packages) found no known vulnerabilities.

- Fifteen settings tests and two workspace tests passed under coverage.
  Standalone X-Plane verification passed. The simulator host remains unverified.
  The Cosmic Ray fixture passed with two killed and two surviving mutants.
- All four pre-commit hooks passed. Both catalogs, resource parity, release
  integrity, wheel and sdist contents and isolated installed CLI checks passed.
  The analyzer suite passed 43 tests.
- The [December 14 measurement](2026-12-14-gz-mindload-qualification.md)
  exceeded the cognitive ceiling of 15 in 55 functions (maximum 34).
  The current publisher check passed at maximum 15 over 1,620 functions,
  matching the [December 24 result](2026-12-24-dependency-maintenance.md#checks-and-limits).
  The verifier change only updates the coverage fixture pin. X-Plane cognitive
  qualification remains deferred and its measurement unknown.

## Update rerun on December 28

At [123e8d0](https://github.com/tvproductions/gzlite/commit/123e8d05461e51daf28e2b13d5fbd1e666cc5ec0),
all 85 registry and tool names across the three locks, build requirements and
uv matched the latest stable [PyPI](https://pypi.org/) versions. The
[Python index](https://www.python.org/ftp/python/) still supports the selected
patches under the N-1 and embedded-host policies. Python 3.15.3 is the latest
stable release. The [CI and component pins](2026-12-24-dependency-maintenance.md)
matched the current releases and tag targets. The catalog cutover below
supersedes that earlier record's development binding.

After locked sync, all applicable registry versions matched their locks.
The workspace selects colorama 0.4.6 only on Windows. Its upgrade dry run
reported a change, but uv regenerated a byte-identical lock in both a copy
and the checkout. All three `uv pip check` runs passed. Locked `uv audit`
and `pip-audit --require-hashes --disable-pip` found no known vulnerabilities
on the checked platform. The hashed exports covered every registry pin
(83, 76 and 20 respectively), subject to platform markers.

The settings loader, 15 settings tests, two workspace tests, standalone
X-Plane check, 43 analyzer tests, cognitive check, catalog validation,
resource parity and release integrity passed. The [same commit's CI](https://github.com/tvproductions/gzlite/actions/runs/52263097258)
passed the full suite, build and installed checks. The host qualification
limits below still apply.

## Maintenance verification

The local 0.31.2 candidate was withdrawn before tagging or publication.
The reviewed-update snapshot was generated through the verified v0.31.1 tag.
Regeneration added one snapshot. The repeat history check, 28 history tests
and 68 update tests passed. Coverage 7.18.1 measured 40% across publisher
lines and branches during the focused update run. Other commands need their
own coverage evidence. The rollback baseline is v0.31.1.

The [Go parity guide](https://github.com/tvproductions/gzglite/blob/546979089b40a1452fdd2a54efd396a574793388/docs/feature-parity.md)
and Go 0.2.1 bundle confirm independent release ownership. The Python snapshot
preserves the existing reviewed update inputs, output and failure behavior.
Companion policy and component selections carry forward from the
[December 24 review](2026-12-24-dependency-maintenance.md#exact-companion-review).

On managed Python 3.14.11 the locked hygiene group checked `src tests tools`.
Ruff C901 and Lizard passed at 20 across the reviewed scope. Lizard counted
1,704 functions. The cognitive qualification and measurement passed at 15,
consistent with the December 24 recovery from the December 14 failure.
All 43 analyzer tests, deptry and the import contract passed. The Cosmic Ray
control killed two mutants and left two alive.

Bandit reported 246 low findings and one medium B506 on the workflow reader,
which uses a SafeLoader subclass. Vulture flagged unused callback arguments
required by the framework interfaces. Interrogate measured 59.2% in `src`
and 34.1% across `src tests tools`, below 80%. The maintainer owns the
documentation backlog and outstanding host checks at the next release review.
Acceptance remains conditional.

## Publisher qualification and cutover

Both published marketplaces select `gzlite-0-31-1` with gzlite 0.31.1,
Superpowers 7.1.0 and gz-skills 0.17.0. Backplane 0.4.0 stays disabled.
The [bundle](../../bundle.json) owns the exact upstream revisions. The
development OpenCode selection already matches. Qualification used macOS
ARM64, isolated profiles and disposable Git checkouts.

- Codex CLI 0.180.0 ran native preparation with invocation-only settings,
  then verified the candidate project file with a cold profile and with
  0.31.0 already cached. The first attempt to seed the older catalog failed
  at marketplace refresh. A retry completed preparation and verification of
  both versions. Each profile found 37 unique candidate skills at root and
  under `src/`, including Git Sync, Update Dependencies, Using Superpowers
  and GZ Lite Update. The outside control had zero candidate skills, the
  profile settings matched their original bytes and the old cache survived.
- Claude Code 2.1.358 registered the pinned checkout in a disposable profile
  and installed all three enabled plugins at project scope. After restoring
  the immutable Git declaration, the root inventory showed versions 0.31.1,
  7.1.0 and 0.17.0. The caches held 1, 15 and 21 skills respectively. Plain
  `src/` and outside inventories showed the installs disabled. Model invocation
  and a second independent machine remain unverified.

The maintainer approved the project-only cutover on this machine's evidence
on December 28. The approval covers the two tracked selections, keeping
second-machine verification open. The prior files at `f907bd3` are the
rollback pair. Restore both together and repeat the root, nested and outside
controls if recovery is needed. Keep prior installs available.

Fresh Codex CLI discovery on the publisher returned 61 skills at the root and
under `src/`. All 37 catalog skills came from 0.31.1, with zero from 0.31.0.
The outside inventory retained all 44 original names and paths and the user
configuration digest matched. The running conversation still lists the old
skills. A fresh session picks up the new sources.

Claude registered the canonical Git URL and full peeled SHA at project scope.
The three project installs matched their pinned revisions and were enabled at
the checkout root. The old installs were disabled. The new installs were
disabled from plain `src/` and outside. Start Claude at the repository root.
The [previous qualification](2026-12-21-publisher-binding-qualification.md)
documents the same directory behavior. Windows and Desktop checks for this
selection remain open.

## December 28 companion update

The development [bundle](../../bundle.json), both marketplace files, their wheel
copies and OpenCode advance gz-skills from 0.17.0 to
[0.17.1](https://github.com/tvproductions/gz-skills/releases/tag/v0.17.1).
The annotated tag peels to `5d0259cb12f13bad8dc31951e9e3b68cf0aa562e`.
The [two workflow changes](https://github.com/tvproductions/gz-skills/compare/v0.17.0...v0.17.1)
apply the consuming project's release eligibility rules. This refresh stays
unreleased at GZ Lite 0.31.1. The [Go bundle](https://github.com/tvproductions/gzglite/blob/546979089b40a1452fdd2a54efd396a574793388/internal/bundle/payload/bundle.json)
also pins immutable sources independently and still selects 0.17.0. The
update preserves project activation and the disabled Backplane selection.

All 85 names across the [publisher](../../uv.lock), [X-Plane](../../baselines/xplane/uv.lock)
and [workspace](../../examples/field-workspace/uv.lock) locks, uv and uv_build
matched PyPI. Managed Python 3.14.11 and 3.12.16 remain current in the selected
families. The workflow pins for checkout 7.0.1, setup-uv 10.4.2 and Codex
0.180.0 matched GitHub and npm. Superpowers 7.1.0 and Backplane 0.4.0 matched
their release commits. Locked sync corrected stale environments. All three
passed uv pip check, locked uv audit and pip-audit on hashed exports.

On Windows, the tagged source passed the GZ Lite catalog check for all 21
skills. Claude strict validation passed for the plugin and the development
marketplace. Bundle validation, wheel resource parity, source and wheel builds,
isolated installed CLI checks, standalone X-Plane checks and the workspace CLI
passed. The embedded host remains unverified.

The publisher's Codex and Claude settings still select the published 0.31.1
marketplace with gz-skills 0.17.0. Fresh Windows Codex CLI discovery found 37
selected skills at root and in `src/` and zero outside. Claude's installed
plugin inventory showed 0.17.0 entries for other projects only. Project-local
Claude discovery here and Windows installation of 0.17.1 remain unverified.
The [upstream installation checks](https://github.com/tvproductions/gz-skills/blob/fd9f4982/docs/evidence/2026-12-28-0.17.1-release.md)
used disposable macOS projects.
