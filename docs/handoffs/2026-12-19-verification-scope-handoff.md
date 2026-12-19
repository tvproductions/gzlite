# GZ Lite verification scope handoff — December 19, 2026

## Resume here

Resume the native qualification work at the OpenCode duplicate-handling check.
Use an isolated copy of an existing profile and verify repository scope and
user-setting preservation. Windows CLI discovery and hosted Windows adopter
verification still need a Windows host. Embedded XPPython3 still needs a
simulator host. Backplane remains deferred.
[Next work](../../ROADMAP.md#close-remaining-nativeplatform-proof-gaps) ·
[Native checkpoint](2026-12-17-mandatory-adopter-naming-layout-handoff.md#resume-here--december-19-2026)

## Published baseline

GZ Lite v0.28.1 is published at `6b7e8b3532b1bf1a282a77cb2e0c748bf6d1d4c5`.
It ships focused local hooks, one full parallel unittest run per migrated
adopter CI job, and the guarded Git lookup fix. Apply the adopter hook and
canonical workflow together during migration. All three publisher CI jobs
passed on the tag commit and the published release guard returned no findings.
The v0.28.0 candidate tag records the cold-cache fixture failure.
[Published release](https://github.com/tvproductions/gzlite/releases/tag/v0.28.1) ·
[Release CI](https://github.com/tvproductions/gzlite/actions/runs/50527135373) ·
[Scope and evidence](../evidence/2026-12-19-verification-cadence.md) ·
[Adopter procedure](../adoption-workflow.md#configure-the-adopter-verifier)

No subsequent release target is selected. On resume, verify live `main` and
reuse applicable CI results. Run the affected checks for new work.
[Verification policy](../engineering/verification-policy.md#control-test-cost-and-repetition)

## Publisher checkout

Fresh Codex CLI 0.179.0 sessions found 37 skills from the tracked v0.20.0
catalog at the root and in `src/`. Both found the Git sync, dependency
maintenance, Superpowers routing, and GZ Lite update skills. The outside
control found zero from that catalog. User settings matched before and after.

The earlier policy and roadmap stash and both superseded December 16 preview
drafts remain local.
