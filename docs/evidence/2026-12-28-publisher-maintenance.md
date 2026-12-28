# Publisher maintenance and catalog qualification — December 28, 2026

## Scope and version

The maintainer requested the four outstanding Python updates and alignment of
the publisher's older binding after the [publication handoff](../handoffs/2026-12-24-152442Z-gzlite-0.31.1-publication-handoff.md).
The [published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.31.1)
and peeled tag agree at `6c3109f1c37d4c7b87ddb792013d8d6f042a122d`.
The [version decision](../versioning.md#required-version-decision-procedure)
is **0.31.1 → 0.31.2** for compatible maintenance of the existing Python
baselines and installed verification contract. Acceptance requires stable
locks, exercised consumers and an installed distribution check. The publisher
binding selects an existing release independently. Version mirrors stay at
0.31.1 until release. No adopter migration or release is included.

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
