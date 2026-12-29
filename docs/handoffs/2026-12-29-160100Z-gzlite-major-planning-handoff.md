# GZ Lite 1.0 planning handoff

## Resume with the 1.0.0 PRD

Read the [draft PRD](../prd-1.0.0.md) against [0.32.0](../../CHANGELOG.md)
and the [roadmap](../../ROADMAP.md). Start with R1. For each proposed feature,
identify the capability a maintainer gains, its requirement and a way to see
it work. Bring back the gaps in one review. Stop before selecting implementation
or a release until the maintainer accepts the scope.

The maintainer directed that every major have an independent PRD. While the
project is pre-1.0, 1.0.0 is the planning target. After it ships, 2.0.0 needs
its own PRD. The maintainer also deferred the Parcel Count test case and
combined adoption report until after 1.0. The roadmap still lists the report
under Next. Reconcile that discrepancy before using it to select work.

## What to carry forward

- Keep the prescribed Python tools, including unittest. Review Python and Go
  against the same engineering obligations, with language-specific tooling.
  R5 describes the proposed parity checks. A shared rules source is under
  separate design review. The historical proposal numbered ADR-0022 has no
  standing here. [Approved ADR-0022](../decisions/ADR-0022-001-declare-absence-of-runtime-settings.md)
  governs projects without runtime settings.
- The draft began against 0.31.1. Check its upgrade scenario and tooling
  requirements against the shipped behavior and the December 29
  [testing rules](../../AGENTS.md#how-testing-works). Keep the
  [publication handoff](2026-12-29-003059Z-gzlite-0.32.0-publication-handoff.md)
  for the separate issue follow-up. Issues #32 and #33 were still open.

## Checkpoint

On December 29, 2026 at 16:01 UTC, main and origin/main matched at
`e7a4ff6` before this save. GitHub's latest release and peeled tag agreed
on v0.32.0 at `a998c92`. This save adds the draft and handoff. No new release
is selected. The maintainer requested handoff and ordinary sync.

Fresh Codex discovery at the root and in docs found the selected 0.31.1
marketplace with gz-skills 0.17.0 and Superpowers 7.1.0. The published bundle
lists gz-skills 0.17.1. Outside discovery used a different source. Recheck
the binding on resume. Check the commit adding this handoff against
[GitHub Actions](https://github.com/tvproductions/gzlite/actions).
