# GZ Lite publisher handoff — December 19, 2026

## Resume here

Continue the v0.28.2 prompt-routing qualification. Recheck live `main` and
its exact-commit CI, then run the bare-prompt fixture on OpenCode 2.6.4 with
the scoped launcher, an invented adopter and a disposable local Git remote.
Require a fresh handoff at the remote tip, a fresh resume that performs the
recorded action, a local-only save with both tips at their original commits,
and a rejected push that preserves the saved handoff. Read files and compare
refs independently of the agent's report. Repeat on the selected Claude
Code binding when its project-scoped discovery is available.
[Pending scope](../../ROADMAP.md#0282-handoff-and-resume-routing) ·
[Prompt checks and Codex results](../evidence/2026-12-19-handoff-resume-routing.md#bare-prompt-trials)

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

The pending **v0.28.2 patch** clarifies the existing `handoff` and `resume`
contract for all adopters. Commit `172d2b0` adds the routing and generated
fragment regression. Commit `b2699b1` records five passing Codex CLI prompt
trials. The bundle, package, lock, plugin manifests and CLI currently report
0.28.1. Run the release procedure when publication is authorized.
[Release scope and verification](../evidence/2026-12-19-handoff-resume-routing.md) ·
[Release procedure](../versioning.md#preparing-and-publishing-a-release)

## Publisher checkout

The branch was `main` at `b2699b1` before this save. The tracked Codex
v0.20.0 catalog discovery passed at the root and in `src/` with an outside
control. The deterministic Codex hook ran only as a disposable probe. The
candidate's prompt routing uses the published skills and project
instructions.
[Native and deterministic evidence](../evidence/2026-12-19-handoff-resume-routing.md#local-verification)

OpenCode duplicate handling, repository scope and settings preservation
passed on macOS. Windows CLI discovery and hosted Windows adopter
verification need a Windows host. Embedded XPPython3 needs a simulator
host. Backplane remains deferred.
[Platform work](../../ROADMAP.md#close-remaining-nativeplatform-proof-gaps) ·
[OpenCode evidence](../evidence/2026-12-17-opencode-nested-discovery.md#december-19-duplicate-handling-check)

The earlier policy and roadmap stash and both superseded December 16
preview drafts remain local.
