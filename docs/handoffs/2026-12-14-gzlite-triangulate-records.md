# TRIANGULATE between SP-BP and xplane-fdau

Study the many things SP-BP and xplane-fdau get right and bring the lessons into
**GZ Lite's own concepts and records**. Both repositories are reference examples
for the review. The maintainer highlighted FDAU's roadmap and changelog as
counterparts worth learning from. Use the [corrected GZ Lite review draft](../superpowers/plans/2026-12-14-gzlite-roadmap-changelog-review.md)
as the starting point.

## Resume the review with the maintainer

Start with FDAU's capability sequence and its user-facing changelog. Compare
them with Backplane's treatment of stable work identity, dependencies, evidence,
release selection and handoff. Include backlog readability, ownership,
what qualifies as done, and how a fresh session finds its next action. Trace a
few actual work items through the two references and through GZ Lite. Identify
which practices transfer and which depend on the reference project's domain or
tracker. Review concrete examples with the maintainer before changing GZ Lite's
artifact contracts.
[FDAU roadmap](https://github.com/tvproductions/xplane-fdau/blob/655942eca35780ad43b68ac5ea575379c2c9a6a8/ROADMAP.md) ·
[FDAU changelog](https://github.com/tvproductions/xplane-fdau/blob/655942eca35780ad43b68ac5ea575379c2c9a6a8/CHANGELOG.md) ·
[FDAU backlog method](https://github.com/tvproductions/xplane-fdau/blob/655942eca35780ad43b68ac5ea575379c2c9a6a8/docs/project/backlog-method.md) ·
[SP-BP governance design](https://github.com/tvproductions/superpowers-backplane/blob/787091a145b200086a609e45c07bbe1875e139c3/docs/superpowers-backplane/specs/2026-10-11-fdau-github-governance-design.md)

Use template upgrade and rollback for a future GZ Lite outcome, 0.25.0 for
published change wording, and the dependency refresh for completed checkout
maintenance outside release scope. Keep the approved published-only changelog
and future-facing roadmap boundaries in view. The maintainer also expressed
interest in Pydantic Settings. Issue #15 describes that separate opt-in recipe.
[Artifact boundaries](../versioning.md#roadmap-and-changelog) ·
[Pydantic Settings #15](https://github.com/tvproductions/gzlite/issues/15)

## Saved work and limits

- GZ Lite #1 closed after the scorer integration and exact-commit CI passed.
  The measured cognitive failures have an owned baseline and remain visible
  in release acceptance. [Closeout](https://github.com/tvproductions/gzlite/issues/1#issuecomment-7716164845) ·
  [Publisher baseline](../evidence/2026-12-14-gz-mindload-qualification.md)
- The lock refresh is routine checkout maintenance. Published **0.25.0**
  remains the baseline and no follow-on release is selected.
  [Maintenance record](../evidence/2026-12-14-dependency-maintenance.md) ·
  [Published release](https://github.com/tvproductions/gzlite/releases/tag/v0.25.0)
- The publisher's tracked Codex binding uses the 0.20.0 catalog. Backplane
  remains disabled and embedded XPPython3 verification remains open.
  [Native development bindings](../structure.md#native-development-skills)

On resume, fetch `origin/main`, read this record, and check the `Check starter`
run for the exact synchronized tip before relying on its Git or CI state.
