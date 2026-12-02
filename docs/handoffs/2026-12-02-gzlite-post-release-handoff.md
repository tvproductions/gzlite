# GZ Lite 0.18.0 post-release handoff

## Resume here

Start in the `gzlite` publisher checkout. Run `git fetch origin main --tags`,
review any divergence, and inspect GitHub Actions for the exact live
`origin/main` SHA. Confirm the annotated `v0.18.0` tag still peels to
`37b34c6cc0944cf77cc6cc89d2fd3ab445c37766`. Check the GitHub release against
that SHA with `uv run --locked gzlite release check --published`. Treat later
main commits as separate verification checkpoints.
[Release](https://github.com/tvproductions/gzlite/releases/tag/v0.18.0) ·
[Git synchronization procedure](../engineering/verification-policy.md#starter-git-synchronization)

## Published and verified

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

## Next authorized adopter work

Framewright is recorded at GZ Lite 0.17.0, source
`1c8844eb8c7f092ffaf3a70dee0a565ed3051810`. Its project-owned macOS/Ubuntu
Python checks and Ubuntu synthetic render passed on pushed main commit
`ebc2de3a231e2fbf188a6f3759bb1a3d4aab3135`. Six unrelated edits stayed local
at that checkpoint. Reinspect the live checkout before preparing an update.
[Framewright CI](https://github.com/tvproductions/framewright/actions/runs/46859329268)

When the Framewright migration is authorized, read its project instructions
and preview `gzlite freshen` from the exact published 0.18.0 source. Review the
fingerprinted plan before applying it. Pin `gzlite[verification]` by full SHA
in the dev lock and reconcile the canonical macOS/Linux workflow and unittest
hook together. Preserve Framewright's coverage, FFmpeg-dependent checks and
synthetic render job. Verify the locked local gate, the hosted jobs at the
exact event SHA, and project-scoped discovery. Review lane selection and any
other open adoption requirements before claiming full conformance.
[Migration and upgrade procedure](../migrating-from-gz-starter.md) ·
[Adopter verifier](../adoption-workflow.md#configure-the-adopter-verifier)

## Other open scope

- The publisher's native development configuration still selects the released
  0.16.0 catalog. Its earlier qualification is historical. Fresh publisher
  discovery did not expose the selected repository skills during 0.18.0 work.
  Ordinary-profile and desktop discovery, the combined OpenCode stack and
  embedded XPPython3 still need their own evidence. Backplane remains disabled.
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
