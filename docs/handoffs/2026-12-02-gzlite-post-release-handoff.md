# GZ Lite 0.18.1 post-release handoff

## Resume here

Start in the `gzlite` publisher checkout. Run `git fetch origin main --tags`,
review any divergence, and inspect GitHub Actions for the exact live
`origin/main` SHA. Confirm the annotated `v0.18.1` tag still peels to
`c8ca6c40b5e12dc73d0a204b5d038623466a3b07`. Check the GitHub release against
that SHA with `uv run --locked gzlite release check --published`. Treat later
main commits as separate verification checkpoints.
[Release](https://github.com/tvproductions/gzlite/releases/tag/v0.18.1) ·
[Git synchronization procedure](../engineering/verification-policy.md#starter-git-synchronization)

On December 2, 2026 CST, the publisher was clean before this handoff update.
Local `main` and `origin/main` matched at
`42e2930ad90d9cd94066850d3bd8544d698f2374`. All three CI jobs passed on that commit.
The release preflight records the same-day freshness evidence for the shared
runtime, action, component and dependency inputs.
[Main checkpoint CI](https://github.com/tvproductions/gzlite/actions/runs/47035579500) ·
[Freshness evidence](../evidence/2026-12-02-0.18.1-preparation.md#freshness-and-audit)

The next release follow-up is fresh native discovery from `gzlite-0-18-1`.
After confirming the release SHA, start with a read-only inventory of the
configured marketplace and discovered skills for the selected host. The
publisher currently selects `0.16.0`, so use a disposable adopter pinned to
`0.18.1` for qualification once that scope is authorized. Follow the host
procedure and record the exact catalog SHA, installed revisions, effective
enablement, and selected skill sources in a fresh session. Check the project
root and a nested directory, then verify the catalog's skills are absent in
an outside control. If the expected sources are missing or duplicated, record
the host and blocker. Obtain separate authorization for any publisher rebind,
real-adopter rollout or change to native activation.
[Host procedures](../adoption.md#updates-and-rollback) ·
[Codex missing-snapshot recovery](../adoption.md#codex)

## Published and verified

- Published **0.18.0 → 0.18.1** as a patch for adopter update verification.
  `gzlite freshen` explains the managed scope of `current`, and `gzl-update`
  requires fresh native discovery before reporting rollout complete. The
  release includes the published 0.18.0 snapshot for migrations.
  [Release scope](../../ROADMAP.md#selected-0181-scope--adopter-update-verification) ·
  [Release preflight](../evidence/2026-12-02-0.18.1-preparation.md)
- All three publisher jobs passed on `c8ca6c40b5e12dc73d0a204b5d038623466a3b07`.
  The published-release guard returned zero findings, and all 369 file and
  symlink entries in the downloaded GitHub archive matched the Git archive.
  GitHub reported immutable releases disabled. Fresh native discovery from
  this new catalog remains unverified.
  [Tagged publisher CI](https://github.com/tvproductions/gzlite/actions/runs/47035254649)

## Earlier 0.18.0 evidence

- Published **0.17.0 → 0.18.0** as a minor release under ADR-0010 edition 1.
  Single-project CPython 3.14 adopters can use the new macOS/Linux verification
  recipe or the default macOS/Windows recipe. `gzlite freshen` distinguishes
  the absence of the canonical recipe from evidence of hosted checks.
  The bundle, package, lock, both plugin manifests and both catalogs were
  verified for the release.
  [Approved decision](../decisions/ADR-0010-001-support-a-posix-adopter-ci-recipe.md) ·
  [Release preflight](../evidence/2026-12-02-0.18.0-preparation.md)
- All three publisher jobs passed at the tagged SHA. The published-release
  guard returned zero findings. The downloaded GitHub source archive matched
  all 367 files and symlinks in the Git archive. GitHub's immutable-release
  setting was disabled at publication.
  [Tagged publisher CI](https://github.com/tvproductions/gzlite/actions/runs/46862351283)
- The private POSIX fixture passed on hosted macOS ARM64 and Ubuntu x64.
  Both used the exact fixture event SHA, checked their uv archive, and
  passed the project gate. The installed verifier preserved the reached
  assertion in the negative control. The qualified recipe and executable
  inputs match the published release.
  [Hosted qualification record](../superpowers/plans/2026-12-02-posix-adopter-ci.md#hosted-qualification--december-2-2026)
- On December 2, all 76 registry selections and the selected runtime, Action,
  and component pins matched official stable sources. Both locked dependency
  exports returned no known advisories. Reuse that evidence while the inputs
  and review date remain applicable.
  [Freshness and audit evidence](../evidence/2026-12-02-0.18.0-preparation.md#freshness-and-dependency-evidence)

## Framewright migration and remaining adoption checks

Framewright migrated from GZ Lite **0.17.0 to 0.18.0** in pushed commit
`91770678f8c42094de75b197fbe4a597ca5f2a94`. Its starter lock and dev verifier
both pin `37b34c6cc0944cf77cc6cc89d2fd3ab445c37766`. The canonical macOS/Linux
workflow and the project-owned Python gates passed on that exact commit, as
did the Ubuntu synthetic render smoke test.
[Canonical workflow](https://github.com/tvproductions/framewright/actions/runs/46866868898) ·
[Project workflow](https://github.com/tvproductions/framewright/actions/runs/46866868984)

Framewright's migration record reports 27 passing local tests, four passing
hooks, a passing local synthetic render, and isolated Codex CLI discovery of
37 enabled skills inside the project and zero from that marketplace outside.
[Framewright migration handoff](https://github.com/tvproductions/framewright/blob/91770678f8c42094de75b197fbe4a597ca5f2a94/docs/handoffs/2026-10-14-framewright.md#migration-save-point)

In the ordinary profile on Codex CLI 0.173.0, the `gzlite-0-18-0` marketplace
snapshot was missing. `codex plugin marketplace upgrade gzlite-0-18-0 --json`
from Framewright resolved the snapshot at the pinned release SHA. A fresh
`skills/list` with `forceReload` returned 37 enabled skills from that catalog,
including one `gzlite:gzl-update`, at the root and in `src/`. The outside
control returned zero from that catalog. Desktop discovery, explicit lane
selection and deeper adoption checks remain open. Preserve the six unrelated
local edits when resuming Framewright's adoption work.

## Other open scope

- GitHub had three open issues on December 2. The Go tier awaits first-release
  scope and platform decisions. The Pydantic Settings recipe is unscheduled.
  Cognitive engine integration awaits an upstream candidate. Issues #19 and
  #20 were closed as completed.
  [Go tier #21](https://github.com/tvproductions/gzlite/issues/21) ·
  [Pydantic Settings #15](https://github.com/tvproductions/gzlite/issues/15) ·
  [Cognitive engine #1](https://github.com/tvproductions/gzlite/issues/1)
- The publisher's native development configuration still selects the released
  0.16.0 catalog at `887d5363f44fbb33043138f9a5c347e6b5829705`. Fresh ordinary
  Codex CLI 0.173.0 `skills/list` calls with `forceReload` found the enabled
  GZ Lite, gz-skills and Superpowers skills from that catalog at the root and
  in `src/`, including one `gzlite:gzl-update`. The outside control found zero
  from that catalog. Desktop discovery, the combined OpenCode stack and
  embedded XPPython3 still need evidence. Backplane remains disabled.
  Cognitive measurement is **DEFERRED / UNKNOWN**, with ceiling 15.
  [Native development skills](../structure.md#native-development-skills) ·
  [0.16.0 evidence](../evidence/2026-12-02-0.16.0-release.md)
- The last recorded real `gz-mindload` observation was 0.15.0. Its rollout
  and fresh-session checks have separate approval and evidence.
  [Prior adopter observations](2026-12-01-gzlite-0.16.0-plugin-delivery-handoff.md#evidence-from-gz-mindload)
- Strict-hexagonal follow-up, lite records, and the Go tier retain separate
  scope. Lite records await explicit approval of ADR-0005 edition 3.
  [Roadmap](../../ROADMAP.md#lite-management-records-and-follow-through) ·
  [Proposed ADR edition](../superpowers/specs/ADR-0005-003-own-lite-management-records-in-the-starter.md) ·
  [Go tier handoff](2026-11-28-gzglite-design-continuation.md)
