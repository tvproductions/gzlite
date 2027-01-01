# Python 1.0 acceptance review

**Coverage of this review.** The results here apply to R1–R4. The
[additional proposals](../prd-1.0.0.md#proposed-requirements-for-review)
need a separate scope decision. Reuse the observations below for any
overlapping criterion only where the revision, environment and outcome match.

The [PRD](../prd-1.0.0.md) defines the intended outcomes. The checks below
compare the [0.32.0 baseline](../../CHANGELOG.md) with the local candidate.
The maintainer's direction to proceed covers R1–R4. The combined report and
Parcel Count remain deferred.

| Requirement | Result | Remaining evidence |
| --- | --- | --- |
| R1 | Independent selection and resume passed. Reused PRD text failed even after removal of the earlier changelog heading. | Human review of substantive differences for each major. |
| R2 | Four installed examples preserved the original behavior. Both profiles rejected a substitute runner. | Hosted full run for a selected candidate and qualified Heavy workflow. |
| R3 | Nested discovery followed the project binding and returned to the old catalog after recovery. | Live invocation on each claimed host and simulator behavior. |
| R4 | Fresh clones agreed on delivery using Lite records and a project tracker. Local guidance survived an overlapping update and rollback. | Repeat the update with the published successor's exact artifact. |

## R1 · Selecting work

The previous release guard accepted a copy of the first major's PRD under a new
title and path. The [regression](../../tests/test_release_check.py) reproduced
the false pass in an isolated Git repository. The [guard](../../src/gzlite/release_check.py)
now rejects the second tag even after the working copy acquires a new body.
A second tag containing independent outcomes passed. Whitespace-only edits
cannot change the result. A maintainer still judges substantive independence.

An independent reviewer read the [managed instructions](../../templates/AGENTS-gzlite.MD)
in a fresh session before seeing this review. The accepted 1.0 revision A
required E1 to protect local instructions. The reviewer selected only P, the
conflict preview that leaves local bytes intact. T copied E1 but changed a
theme. F referred to absent E9. Both remained open. On resume, a newer
roadmap deferred P despite a handoff recommending it. The reviewer selected
nothing and retained all three proposals. Removing acceptance stopped
selection at intake and resume. This was a manual exercise of agent judgment.

Review also exposed a second false pass. Dropping the dated entry for the
first major hid its body from the comparison. A focused regression failed
before the correction and passed when the guard included major tags.

## R2 · Python adoption

Used disposable projects, managed CPython 3.14.11 and locked uv execution.
The [application migration](../engineering/astral-migrations.md) supplied the
example. The development pins came from the checkout. The original flat
application passed its public unittest before migration.

| Project | Lite | Heavy |
| --- | --- | --- |
| New application | Installed CLI returned 7 | Installed CLI returned 7 |
| Migrated application | Same output, local notes preserved | Same output, local notes preserved |

For each cell, select the profile, lock and sync, run Ruff check and format
verification, ty and the product unittest, build the wheel and install it in
a separate empty environment. Run the entry point outside the checkout.
All four produced the original total for 2 and 5. Both profiles also rejected
a hook that exits zero without running unittest. Restoring discovery collected
one passing case. Changing its expected total made verification fail while
the profile stayed intact. The [CLI test](../../tests/test_verification.py)
retains the replacement and recovery control. The [adoption checks](../../tests/test_starter.py)
also covered blocked writes, preserved instructions and an idempotent retry.

This exercises the shared Python baseline with an explicit profile. Heavy
workflow execution still needs its own qualified environment. The publisher's
[push gate](../../.github/workflows/check.yml) has separate scheduled and
manual paths. A hosted full run on a release candidate remains outstanding.

## R3 · Host scope and recovery

Used the macOS arm64 Codex CLI and fresh app-server processes in a temporary
Git repository. Copied the two existing plugin caches into a private profile,
trusted only the fixture there and changed only its project binding. Checked
the installed update, Git sync, dependency and Superpowers entry skills.

| Selected catalog | Root | Nested `src/` | Outside control |
| --- | --- | --- | --- |
| 0.31.1 | 4 from 0.31.1 | 4 from 0.31.1 | 0 |
| 0.32.0 | 4 from 0.32.0 | 4 from 0.32.0 | 0 |
| Restored 0.31.1 | Original paths | Original paths | 0 |

The local publisher still selects 0.31.1. The isolated project picked up
gz-skills 0.17.1 with 0.32.0 and returned to 0.17.0 on recovery. The outside
control and user configuration matched the originals. An untrusted checkout
did not expose the selected project skills. The [native recovery tests](../../tests/test_freshen.py)
separately covered stale review data and a failed discovery after apply.

These are discovery observations. Live skill invocation through all three
states, Windows on the selected revision, Claude project discovery, nested
OpenCode and a simulator plugin run remain open. Keep the
[prior host limits](2026-12-28-adopter-documentation-and-verification.md#host-evidence-and-limits)
with each claim. Backplane remains disabled.

## R4 · What landed and what shipped

Applied the [publication procedure](../versioning.md#trace-a-selected-outcome-to-publication)
in a disposable Git repository. The milestone had a conflict preview, path
reporting and a deferred theme. The first two were selected. A merge delivered
the preview. A squash delivered path reporting, then a revert removed it.
The theme commit copied the reporting ID. An independent clone resolved the
annotated fixture tag and compared each landed revision with its first parent.
The tagged tree retained the preview and lacked reporting. Only the preview
qualified as delivered. The copied ID could not close reporting or bring the
theme into scope. The theme file in the candidate was an extra change requiring
reconciliation before publication. The fixture stayed local.

Repeated the case on the source at `24c32a8` with managed Python 3.14.11.
Two disposable projects used separate Git histories. Both removed the extra
theme change before the local annotated tag. In each fresh clone, the preview
was present, the path and theme were absent, and reporting and theme stayed
open. The temporary clones were discarded after verification.

For Lite, pin the scope and evaluation to Git, verify the evidence sources
and run `gzlite records check --project . --require-tracked`. All twelve paths
passed. The roadmap retained both open outcomes and the changelog showed
the preview. For Heavy, read the tracker from the clone and check that it
retains the reopened and deferred work without adding Lite sidecars. This
exercises the [existing project authority](../adoption-0.5.md) while Backplane
is deferred. Backplane execution still needs qualification.

For the upgrade, derive the original configuration from the peeled local
`v0.32.0` tag with the [snapshot builder](../../tools/build_release_history.py)
and render a disposable Claude adopter. Replace its managed instructions with
local guidance. Exercise the working tree as a candidate with the test
fixture's stand-in release identity and an in-memory historical snapshot.
The preview listed the managed file, reported a conflict and withheld its
fingerprint. A fabricated fingerprint failed without altering adopter files.
Review the target with the local guidance restored, apply its fingerprint
and compare bytes. Rollback with its own fingerprint restored the original
files and the next export reproduced the conflict.

The [round-trip regression](../../tests/test_reviewed_freshen_cli.py) checks
the blocked write, reviewed bytes, rollback and repeat preview. The
[0.32.0 installed rehearsal](../handoffs/2026-12-29-003059Z-gzlite-0.32.0-publication-handoff.md)
remains the last published control. Repeat on the installed successor with
its real revision, command reference and both settings checks before claiming
the next upgrade.

### Rebuilding the upgrade baseline

The first build through `v0.32.0` stopped at the
[withdrawn 0.31.2 candidate](../evidence/2026-12-28-publisher-maintenance.md#maintenance-verification).
The builder now recognizes only that revision and version. The
[regression](../../tests/test_history.py) rejects a later untagged occurrence.
An in-memory rebuild resolved 50 releases, retained all prior revisions and
snapshots, and ended at the peeled 0.32.0 commit. The withdrawn version was
absent. The baseline rehearsal used a local insertion in the same gap as
the new selection instructions. The failed apply preserved the tree, the
approved bytes survived apply and rollback restored the initial files.
The second preview reproduced the operations and conflict.

## Release decision

**0.32.0 → 0.33.0, selected minor.** The published baseline is the annotated
`v0.32.0` tag at `a998c92cf9d7939a66c45466be0aaefe2c99e5ff`. The
[version policy](../versioning.md#required-version-decision-procedure) calls for a minor increment during 0.x because
the managed instructions add an obligation that existing adopters must
reconcile. The maintainer authorized this release under R1–R4 on January 1, 2027.

The bounded outcome is to select work against accepted requirements and
preserve its history through publication (R1 and R4.1–R4.3). The candidate
adds selection and resumption guidance, a guard against repeated PRD bodies
and controls for the verifier and reviewed update. Those checks protect R2.1
and R3.2. Existing CLI syntax and managed state formats are preserved.

The release-history correction protects R4.2. The
[following minor](../../ROADMAP.md#brownfield-workflow)
owns mandatory workflow adoption and the brownfield pilot.

Reviewed the changes since 0.32.0 against the R1–R4 portion of the
[governing draft](../prd-1.0.0.md) at `24c32a8`. Update the verifier pin
in locks, hooks and CI together. Inspect the managed fragment in the reviewed
preview and keep local instructions during reconciliation. Use the installed
successor for the final upgrade and recovery check. R6–R14 remain proposals
for the 1.0 review. Go delivery, companion activation and the post-1.0
deferrals stay outside this release.

## Publisher preflight

On January 1, 2027 the latest stable GitHub release, remote annotated tag,
local peeled tag and publication target agreed on 0.32.0. The existing push
check passed at `24c32a8`. Use the tagged commit for release checks.

The [publisher lock](../../uv.lock), two project locks, build pin and uv
covered 84 registry
and tool names after resolution. The final comparison with [PyPI](https://pypi.org/)
found no remaining drift. The [Python index](https://www.python.org/ftp/python/)
showed 3.15.3 stable. Retain managed 3.14.11 under the publisher family policy
and 3.12.16 for the [standalone simulator baseline](../../baselines/xplane/pyproject.toml).
The [workspace](../../examples/field-workspace/uv.lock) and both other environments
synced and passed package consistency, locked uv audits and hashed registry
pip-audit checks. The settings verifier, two workspace tests and standalone
X-Plane checks passed. Embedded behavior needs a consuming plugin.

| Selection | Previous | Candidate |
| --- | --- | --- |
| attrs | 26.1.0 | 26.2.0 |
| gz-mindload | 0.1.1 | 0.2.0 |
| Lizard | 1.26.2 | 1.26.3 |
| pydantic-settings | 2.16.4 | 2.17.0 |
| unittest-parallel | 1.9.0 | 1.9.2 |
| Vulture | 2.16 | 2.17 |

Verified upstream release tags and commits for [checkout](https://github.com/actions/checkout/releases/tag/v7.0.1),
[setup-uv](https://github.com/astral-sh/setup-uv/releases/tag/v10.4.2)
and the [bundle](../../bundle.json). Keep uv and uv_build 0.14.0, Ruff 0.17.8,
ty 1.5.0, Superpowers 7.1.0, gz-skills 0.17.1 and disabled Backplane 0.4.0.
The publisher still selects 0.31.1 with gz-skills 0.17.0. This release uses
the repository checks directly. The existing host limits above still apply.

Lizard 1.26.3 initially failed the 1.26.2 guard. Comparing both versions on
identical `src tests tools` inputs produced equal module and function scores
for 1,716 functions, maximum 20. The existing contract stands. All 43 analyzer
checks passed. Ruff C901, deptry and the import contract passed. The
[December 14 measurement](../evidence/2026-12-14-gz-mindload-qualification.md)
had 55 functions above 15 and a maximum of 34. The publisher's new engine
passed qualification and the ceiling of 15. Embedded cognitive measurement
remains deferred and unknown. The Cosmic Ray fixture killed two mutants and
left two alive. The focused retitle regression measured 73% line and branch
coverage of the release checker.

Bandit found 246 low findings and one medium B506 in the workflow reader
using a SafeLoader subclass. Vulture flagged callback arguments required by
the framework. Interrogate measured 59.4% in src and 34.0% across the three
trees, below 80%. The maintainer retains the documentation backlog and
host checks for the next release review. Acceptance remains conditional.
