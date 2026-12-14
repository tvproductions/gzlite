# GZ Lite handoff policy and Backplane review — December 12, 2026

## Resume here

Fetch `origin/main` and the version tags. Check the worktree, branch alignment,
and the `Check starter` run for the exact tip. `v0.21.2` is the published
baseline. The roadmap records the proposed `0.22.0` minor and its acceptance
criteria. Resume with native prompt-routing qualification for `handoff`,
`handoff + git sync`, and `handoff only`.
[Published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.21.2) ·
[0.22.0 scope](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md#selected-0220-scope--synchronize-handoffs-by-default)

The maintainer wants to complete SP-BP so its workflow distinguishes approved
requirements, Superpowers feature design, architectural decisions and outcome
evidence. Backplane's `main` was clean and matched its remote at `787091a` when
checked. Review the exact Backplane 1.0 PRD draft 5 in that checkout. Its handoff
records approval of that draft as the prerequisite for implementation intake
under #44 and planning the external pilot. The handoff does not record an
approval of the draft.
[Backplane handoff](https://github.com/tvproductions/superpowers-backplane/blob/787091a145b200086a609e45c07bbe1875e139c3/HANDOFF.md) ·
[Backplane 1.0 PRD draft 5](https://github.com/tvproductions/superpowers-backplane/blob/787091a145b200086a609e45c07bbe1875e139c3/docs/superpowers-backplane/specs/backplane-1.0-prd.md) ·
[Heavy SDD #44](https://github.com/tvproductions/superpowers-backplane/issues/44)

## GZ Lite checkpoint

This checkpoint includes the handoff default, the managed adopter instructions
and the ADR policy clarification. The continuation plan links to its feature
scope and to the approved decision governing the local save transaction. The
proposed ADR-0015 was withdrawn. ADR-0014 edition 1 remains a separate draft
about continuation storage and recovery. The version mirrors retain `0.21.2`
under the release procedure for preparatory commits.
[Handoff rule](../engineering/verification-policy.md#handoff-and-resume) ·
[ADR policy](../engineering/architectural-decisions.md#recognize-reuse-and-align) ·
[Continuation plan](../superpowers/plans/2026-12-11-live-lite-continuation.md) ·
[ADR-0014 draft](../evidence/2026-12-11-gzlite-consultation-verification-and-proposals.md)
