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

## Checkout-local activation trial

On the same Mac, use the approved [local activation design](../superpowers/specs/2026-12-13-codex-local-activation-design.md)
and Codex CLI 0.177.3 with a disposable home. The first independently
trusted checkout started without any plugin snapshot. The second
checkout shared the same disposable profile. Neither used the live
project's activation. Commands used the checkout's locked uv environment.

| Trial | Observed result |
|---|---|
| Bootstrap with the 0.20.0 selection and no effective file | Explicit reviewed apply returned verified. |
| Ordinary fast-forward to the 0.18.2 selection | The 0.20.0 effective file remained byte-identical. Preview reported stale. Explicit apply verified 0.18.2. |
| Ordinary fast-forward back to 0.20.0 | Preview reported 0.18.2 effective and 0.20.0 desired. Explicit apply verified the switch. |
| Second checkout with tracked 0.18.2 | Save-prior verified and saved the tracked file. A fast-forward to converted 0.20.0 removed the old file. |
| Recovery from the reviewed prior commit with the saved copy present | The restored 0.18.2 file matched the old blob byte for byte. The operation reported desired_current false. Explicit reconciliation then verified 0.20.0. |

The native checks cover a fresh root and nested process and an outside
control. These trials exercised the developing implementation, including
first-migration recovery on core commit `7aee6f4`. They do not qualify
Desktop, Windows or a second machine. Do not convert the publisher on
this evidence alone. The automated regression tests exercise failure
injection and fixture histories independently of the network.

The revised backup implementation in `504f5b2` passed a repeat on a
third disposable checkout in that profile. The first transition removed
the tracked file, the verified private backup restored its exact bytes,
and reconciliation verified the new binding. The Git worktree remained
clean. The new snapshot resolved to the recorded 0.20.0 SHA above with
gz-skills 0.15.1, Superpowers 7.0.2 and gzlite 0.20.0. Backplane 0.4.0
remained disabled. The live publisher binding and user configuration
checksum were unchanged.

## Safety boundaries

The recovery tests include interrupted writes, competing changes, missing
history and a malformed replacement. Private scratch data stays under
checkout-specific Git metadata on the same filesystem so an ordinary
Git add cannot capture it. A crash during a partial write can leave a
private temporary file there. Cross-device staging is refused.
A shallow clone with neither recorded local state nor visible conversion
history may lack evidence that a deleted source was previously managed.

## Older snapshot with restricted network access

In a separate disposable Codex home containing only the 0.18.2 project
snapshot and plugin cache, replayed the incoming side of managed sync
with a local origin. Fetched, inspected the single source-file diff and
fast-forwarded. The checkout matched its origin with a clean worktree.
The source selected 0.20.0 and the ignored file retained 0.18.2.
Fresh app servers returned 37 project skills at root and in `src/`,
including Git Sync, Update Dependencies and GZ Lite Update from the older
cache. The outside control returned zero project skills. The probe used
the restricted network sandbox and did not require a new download.
It covers incoming Git operations, not a remote push or hosted CI.

## Local verification

All 60 Codex unittest cases passed at `db4bceb`, including the public command replay,
both adopter lanes, trust changes, competing edits and interruption.
The repository hooks passed on the implementation commits. Both catalog
checks, packaged resource comparison, build from source and isolated wheel
verification passed. The wheel gate now replays checkout activation through
the installed implementation. An extra unfiltered Ruff format scan also
checked Markdown and flagged an unchanged historical example in
`docs/superpowers/plans/2026-11-16-application-foundations.md`. The normal
Python format gate passed.

Final review found two gaps. A converted adopter could select a catalog
that disagreed with its lock, and file-only repair could copy inherited
marketplace names into Git. The fixes bind the reviewed input to adopter
provenance and restrict inherited duplicate suppression to the local file.
The scoped re-review cleared both findings. The installed wheel passed
the updated operation tests.

On that commit, a fresh disposable checkout with both snapshots available
verified 0.18.2. A direct fast-forward preserved the exact effective file
and reported the desired 0.20.0 selection as stale. Reviewed apply then
verified 0.20.0. The disposable profile checksum stayed unchanged through
both operations. This was another checkout on the same Mac.

## Two-machine CLI qualification

The [same replay](../../tools/verify_codex_activation.py) passed on this
macOS ARM64 host and a separate [GitHub-hosted Ubuntu runner](https://github.com/tvproductions/gzlite/actions/runs/49113337299)
with Codex CLI 0.177.3. The runner tested commit
`0ae746c7e745703e0ea51d1f717d3ba4e1279a04`. Run the manual
[qualification workflow](../../.github/workflows/codex-qualification.yml)
on a trusted revision to repeat it.

Each run bootstrapped an empty profile, verified a legacy checkout,
recovered after Git removed its tracked settings, and exercised both
direct pull and fetch followed by reviewed fast-forward. Both checkouts
kept the old effective bytes until explicit activation. The first apply
prepared the replacement and the other reused that prepared snapshot.
The four required skills resolved under the 0.18.2 cache before and after
each pull and under 0.20.0 after activation, at the root and in `src/`.
The native verifier checked installed revisions against the release pins.
The outside inventory and profile bytes were unchanged. Both worktrees
were clean. Failed preparation and retry are covered by
[fixture tests](../../tests/test_codex_operations.py), separately from
the successful native runs.

This qualifies the tested CLI transition. Desktop reload and Windows
remain unverified. The live publisher still uses its tracked binding.
A coordinated first pull and maintainer approval remain prerequisites
to conversion.
