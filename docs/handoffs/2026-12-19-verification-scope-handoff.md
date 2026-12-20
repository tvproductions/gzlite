# GZ Lite publisher handoff — December 20, 2026

## Resume here

Recheck `main` and its exact-commit CI, then continue the
[remaining native and platform qualification](../../ROADMAP.md#close-remaining-nativeplatform-proof-gaps).
Windows CLI discovery and hosted adopter verification are the first platform
priorities when a Windows runner is available. Use a disposable adopter and
check the root, nested, and outside scopes against the exact selected sources.
Embedded XPPython3 verification still needs a simulator host.

Use the existing [Antigravity plan](../superpowers/plans/2026-12-09-agy-harness.md)
and the December 20 evidence to draft opt-in workspace guidance as independent
work. Cover exact-SHA staging, `/skills` source checks, and rollback. Keep
Muse's mixed-host duplicate finding visible when reviewing its parallel plan.
Review that bounded work before selecting a new version or promoting a native
adapter. Backplane remains deferred.

## Released baseline

The published `v0.28.2` tag resolves to `385ef7895dff4e4aed3325bb5cd8e3bae9f777e4`.
The bundle, package, lock, manifests, and catalogs agree on the release version.
The first hosted test run caught a temporary Git maintenance lock in the Codex
activation fixture. The retry passed all three jobs on the same commit, and the
published release guard returned no findings. The shipped milestone was removed
from the active roadmap. The next release scope and version are open.
[Published release](https://github.com/tvproductions/gzlite/releases/tag/v0.28.2) ·
[Exact-commit CI](https://github.com/tvproductions/gzlite/actions/runs/50634045060)

The preparatory fix at `fc9c338` restores project instructions in the scoped
OpenCode launcher and embeds the published `v0.28.1` snapshot for reviewed
updates. Both regressions failed before the fix and passed after it. A clean
candidate checkout passed the full local hooks, bundle/catalog validation,
resource parity, and both source-independent builds on uv 0.14.0 and managed
CPython 3.14.11. The isolated installed-artifact checks passed. The cognitive
check scored 1,582 functions with a maximum of 15 and no violations. Ruff C901,
Lizard C/C/C, deptry, and the import contract also passed.

The maintainer clarified that the patch should let the skills recognize the
natural bare prompt. Deterministic dispatch belongs outside this scope.
OpenCode 2.6.6 received the exact routing fragment with the corrected launcher.
A fresh session given only `handoff` loaded `gzs-router` and
`gzs-session-handoff` from the selected gz-skills plugin. Another session loaded
the router and Git sync skill.

End-to-end OpenCode execution remains variable in the local Gemma 4 samples.
One trial pushed an unintended resume file alongside the handoff. The
project-owner fixture saved only the handoff and left both refs unchanged.
The `handoff only` sample also performed extra work. A Claude Code 2.1.353
resume sample with session-scoped pinned plugins and inline root routing
wrote the expected file and left both refs unchanged. Current project-scoped
Claude handoff and blocked-sync coverage remain open. The published release
notes record these limits.

The maintainer approved ADR-0012 edition 1. Independent follow-up evidence
covers Antigravity's exact-SHA workspace inventory and Muse's flat skill
discovery. A mixed-host test confirmed 36 duplicate skill names when Muse's
optional pinned links were visible alongside Codex's native catalog.
[ADR-0012](../decisions/ADR-0012-001-provision-additional-harnesses-at-repository-scope.md) ·
[Antigravity](../evidence/2026-12-20-agy-workspace.md) ·
[Muse](../evidence/2026-12-20-muse-workspace.md)

The [optional Pydantic Settings recipe](../engineering/pydantic-settings-recipe.md)
records the Python 3.14 fixture result for issue #15. Its adoption and any
release scope still need review.

## December 19 published baseline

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

The **v0.28.2 patch**, then pending, clarified the existing `handoff` and `resume`
contract for all adopters. Commit `172d2b0` adds the routing and generated
fragment regression. Commit `b2699b1` records five passing Codex CLI prompt
trials. At that checkpoint the bundle, package, lock, plugin manifests and
CLI reported 0.28.1.
[Release scope and verification](../evidence/2026-12-19-handoff-resume-routing.md) ·
[Release procedure](../versioning.md#preparing-and-publishing-a-release)

## Publisher checkout

At 08:07 CST on December 20, local and remote `main` matched at
`756bba087ceee8f60f98632b01f039e713be7503`. All three hosted jobs passed on that
commit. The tracked worktree was clean before the requested fresh handoff and
Git sync. The publisher keeps its tracked Codex v0.20.0 catalog. The released
prompt routing uses published skills and project instructions. The exact-prompt
hook remains a disposable qualification probe.
[Verified publisher CI](https://github.com/tvproductions/gzlite/actions/runs/50634934778)

The handoff commit's hosted run hit the Git maintenance-lock race in a second
Codex activation test. The follow-up disables automatic maintenance in the
disposable repositories used by that test module, preserving its full
before-and-after comparison. Recheck exact-commit CI on the latest `main`.
[Handoff CI failure](https://github.com/tvproductions/gzlite/actions/runs/50634711189) ·
[Git automatic maintenance](https://git-scm.com/docs/git-maintenance#Documentation/git-maintenance.txt-maintenanceauto)
[Native and deterministic evidence](../evidence/2026-12-19-handoff-resume-routing.md#local-verification)

OpenCode duplicate handling, repository scope and settings preservation
passed on macOS. Windows CLI discovery and hosted Windows adopter
verification need a Windows host. Embedded XPPython3 needs a simulator
host. Backplane remains deferred.
[Platform work](../../ROADMAP.md#close-remaining-nativeplatform-proof-gaps) ·
[OpenCode evidence](../evidence/2026-12-17-opencode-nested-discovery.md#december-19-duplicate-handling-check)

The earlier policy and roadmap stash and both superseded December 16
preview drafts remain local.
