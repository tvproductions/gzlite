# GZ Lite handoff · December 28, 2026

## Resume here

Recheck `main`, `origin/main`, the latest release and the selected
[roadmap case](../../ROADMAP.md#design-stage-adopter-acceptance-case).
The [Parcel Count exercise](../engineering/adopter-acceptance-case.md)
is ready for design review. Replay the combined N and D case against the
control. Remove fresh host discovery and supply the wrong ADR edition.
Both gaps must remain visible. Restoring discovery alone should clear adoption
and leave release preparation blocked by the edition mismatch. Restore both
original receipts and the control should again be eligible for preparation.

If the review exposes a discrepancy, identify the record and the expected
outcome before planning implementation. Keep this a read-only review. The
maintainer selected the worked case and deferred platform qualification.
Implementation, a new product PRD and publication require separate scope.
Follow the [resume procedure](../engineering/verification-policy.md#handoff-and-resume).

## What the maintainer settled

- GZ Lite supplies the full governance baseline. The adopting agent can assess
  an existing project individually and offer a best-effort migration plan.
  Keeping an old workflow operational falls outside the acceptance case.
- Routine dependency and tool refreshes stay unreleased. Before selecting or
  reusing any patch, trace it to a specific commitment, a compatible correction
  or clarification, and verification. Recheck even a named target before
  release edits. [Version decision](../versioning.md#required-version-decision-procedure)
- The [maintenance record](../evidence/2026-12-28-publisher-maintenance.md)
  withdraws the local 0.31.2 candidate. The published baseline remains
  [v0.31.1](https://github.com/tvproductions/gzlite/releases/tag/v0.31.1)
  at `6c3109f1c37d4c7b87ddb792013d8d6f042a122d`. There is no pending target.
  The profile and release numbers in the example belong to the fictional CLI.

## Checkpoint before the sync

At 11:13 UTC on December 28, local `main` was three commits ahead of the
fetched `origin/main`. The first embedded the published update snapshot,
the second prepared the withdrawn patch, and the third restored the published
mirrors. The net change across those commits was the snapshot and maintenance
evidence. The index was empty. Local edits covered `AGENTS.md`,
`docs/versioning.md`, `ROADMAP.md` and the new case. This checkpoint travels
with those edits. On resume, compare the commit that introduced this file
with the remote and inspect its exact GitHub Actions run.

The maintainer authorized this handoff and ordinary sync in GZ Lite.
The sibling `gz-skills` checkout holds separate, uncommitted edits to
`gzs-update-dependencies` and `gzs-release` for the pending 0.17.1 bundle.
They require separate qualification and publication before a reviewed pin
change here. The tracked publisher binding still selects the published
0.31.1 catalog and gz-skills 0.17.0. Recheck discovery on resume.

## Evidence and limits

The [verifier probe](../engineering/adopter-acceptance-case.md#what-the-current-tools-establish)
ran in a disposable project. The command succeeded with three release-record
gaps and rejected invalid settings. The fixture distinguishes proposed report
outcomes from observed command results. Focused settings, release, records
schema and verification tests passed with one Windows-only junction skip.
The release history reproduced through v0.31.1 and the published release
guard returned no findings before this save.

The maintainer deferred [platform work](../../ROADMAP.md#next). The embedded
simulator, second machine, Windows and Desktop still need their own evidence.
Backplane stays disabled. The maintenance record retains the measured
documentation gaps and conditional acceptance. The proposed change to the
lite continuation in ADR-0014 remains unapproved. Keep the current
[live continuation](../decisions/ADR-0013-002-verify-the-live-lite-continuation.md)
and its owning project records intact.
