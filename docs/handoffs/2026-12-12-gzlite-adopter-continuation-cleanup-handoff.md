# GZ Lite adopter continuation cleanup — December 12, 2026

## Resume here

Fetch `origin/main` and the version tags. Check the worktree, branch alignment,
and `Check starter` CI for the exact tip. Verify that the published
`v0.21.1` tag still identifies the release commit below. In the locked
publisher environment, `uv run --locked gzlite release check --published`
should return zero findings. Review the pending 0.21.2 scope before any
separately authorized release work.
[Handoff policy](../engineering/verification-policy.md#handoff-and-resume) ·
[Git sync procedure](../engineering/verification-policy.md#starter-git-synchronization)

## Adopter follow-up

The audit found projects with session state or resume pointers in standing
files. Adopters keep that state in their existing continuation records and
keep inherited publisher checkpoints out of resume discovery. Review each
project's existing authority before changing it. The maintainer authorized
local cleanup in two adopters. Their worktree evidence belongs to the
associated local checkpoint and any further work follows their project scope.

## Publisher and remaining scope

Before this save, `gzlite/main` was clean and aligned with `origin/main` at
`9cc114603165aed5ee603103973527c342b6db40`. The published `v0.21.1` still
points to `c532bf5915f307b0b1126bdd8f09da702b5dac84` and contains the old
publisher pointers. The correction is on main. The PRD guard remains in
the pending 0.21.2 scope.
[Published release](https://github.com/tvproductions/gzlite/releases/tag/v0.21.1) ·
[Pending patch](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md#selected-0212-scope--publisher-major-release-prd-guard) ·
[Previous checkpoint](2026-12-12-gzlite-0.21.1-release-and-prd-guard-handoff.md)
