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
| R1 | The release guard caught a retitled copy. New adopters receive the selection rules. | Independent resume exercise with a stale handoff. |
| R2 | Four installed examples preserved the original behavior. Both profiles rejected a substitute runner. | Hosted full run for a selected candidate and qualified Heavy workflow. |
| R3 | Nested discovery followed the project binding and returned to the old catalog after recovery. | Live invocation on each claimed host and simulator behavior. |
| R4 | A tagged history exercise and a conflicted update rehearsal passed. | Both record owners and a published successor's exact artifact. |

## R1 · Selecting work

The previous release guard accepted a copy of the first major's PRD under a new
title and path. The [regression](../../tests/test_release_check.py) reproduced
the false pass in an isolated Git repository. The [guard](../../src/gzlite/release_check.py)
now rejects the second tag even after the working copy acquires a new body.
A second tag containing independent outcomes passed. Whitespace-only edits
cannot change the result. A maintainer still judges substantive independence.

The [selection exercise](../versioning.md#select-work-from-the-next-major-prd)
and the [managed instructions](../../templates/AGENTS-gzlite.MD) cover intake,
changed priorities and resume. Apply the control to the upgrade below.
The conflict preview protects the original file. A theme change with the same
ID offers no such protection and the missing criterion cannot be resolved.
After deferral all three stay open. This is the expected selection for an
independent session to reproduce. The adopter test checks delivery of the
instructions. It cannot prove an agent makes that judgment in a fresh session.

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

The [Lite records check](../../tests/test_records_cli.py) exercised tracked,
clean records independently. The history exercise used Git and project-owned
requirements. Running that complete case against both live record owners
remains open. Keep [record ownership](../adoption-workflow.md#adopt-the-lite-management-records)
with each project.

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

## Release decision

**0.32.0 → 0.33.0, proposed minor for the changes under review.** The published baseline is the annotated
`v0.32.0` tag at `a998c92cf9d7939a66c45466be0aaefe2c99e5ff`. The
[version policy](../versioning.md#required-version-decision-procedure) calls for a minor increment during 0.x because
the managed instructions add an obligation that existing adopters must
reconcile. The 1.0 draft guides the work. The maintainer retains the decision
on release contents and publication.

The bounded outcome is to select work against accepted requirements and
preserve its history through publication (R1 and R4.1–R4.3). The candidate
adds selection and resumption guidance, a guard against repeated PRD bodies
and controls for the verifier and reviewed update. Those checks protect R2.1
and R3.2. Existing CLI syntax and managed state formats are preserved.

Before claiming this outcome, reproduce the stale handoff control, verify
the actual migration with local instructions and rollback, and trace the
tagged results in each lane. Use the open items above
to bound any host claims. The maintainer must review the candidate diff and
accept the governing scope. R6–R14 remain proposals. This classification
excludes Go delivery, companion activation and the post-1.0 deferrals.

Scope acceptance and publication are pending. Keep the 0.32.0 version mirrors and changelog
intact until the authorized release step.
