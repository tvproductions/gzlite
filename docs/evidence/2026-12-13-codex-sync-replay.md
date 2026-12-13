# Codex marketplace discovery across a Git fast-forward

On December 13, 2026, Codex CLI 0.177.3 on macOS ARM64 failed to load
`gzlite-0-20-0` in this trusted checkout. The selected root lacked a
supported manifest. The local reflog places the binding change at the
December 12 fast-forward. The December 13 fast-forward left the binding
unchanged. The older snapshots remained present.

## Reproduction

In a disposable clone, detach at `15937cf`. Give each of three isolated
Codex homes a trust entry for the disposable checkout. In their respective
`.tmp/marketplaces` directories, expose no snapshot, only the released
0.18.2 snapshot, or both 0.18.2 and 0.20.0. This replay used symlinks to
existing snapshots. Run `codex plugin marketplace list --json` with each
home from the checkout, then repeat after each `git merge --ff-only`
to the following commits in order. No marketplace refresh runs during
this comparison.

| Commit | Tracked catalog | Empty | Old only | Both |
|---|---|---|---|---|
| 15937cf | 0.18.2 | Missing | Loaded | Loaded |
| af6dce5 | 0.20.0 | Missing | Missing | Loaded |
| c99718e | 0.20.0 | Missing | Missing | Loaded |
| a320484 | 0.20.0 | Missing | Missing | Loaded |

Every missing result reported “marketplace root does not contain a
supported manifest”. The old-only profile reproduced the failure without
deleting any cache. This establishes a sufficient cause for this incident.
It cannot account for every earlier failure.

## Recovery and limits

In the actual publisher checkout, a named refresh of `gzlite-0-20-0`
resolved to `f96c1af578ea826b1eb9cb60d5d136af9e44d00f`. Fresh Codex
app servers reported 37 enabled project skills at the root and in
`src/`. Root discovery confirmed `gz-skills:gzs-git-sync`,
`gz-skills:gzs-update-dependencies` and `gzlite:gzl-update` enabled.
Git Sync declares explicit invocation. The outside control retained
its 21 inherited skills and the user config checksum stayed unchanged.

The matrix measures manifest loading on one machine. It does not test
automatic recovery, another physical host, Desktop session reload or
rollback. The [earlier migration decision](../decisions/ADR-0011-001-verify-codex-before-accepting-a-migrated-binding.md)
covers guarded migrations and explicitly excludes arbitrary Git updates.

## Conversion hazard

A second disposable Git repository tracked the 0.18.2 configuration at
`.codex/config.toml`. Its next commit moved the file to a separate source
path and added the original path to `.gitignore`. A clean clone running
`git pull --ff-only` lost the original file on that transition. After
restoring a local copy, a second fast-forward changing only the source to
0.20.0 preserved the local file byte for byte (`cmp` passed). This tests
Git file behavior only. Recovery on the first transition needs separate
qualification before rollout.
