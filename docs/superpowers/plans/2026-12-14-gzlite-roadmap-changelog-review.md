# GZ Lite roadmap and changelog review

**Status** Draft for discussion. GZ Lite's own records are the review target.
FDAU is the worked example and Superpowers Backplane is a second reference for
work identity, evidence and release authority.

## What to learn from FDAU

FDAU's roadmap connects product architecture to bounded outcomes. The reader
can see why frame closure follows the measurement-frame record, which outcomes
gate the first release, and which work belongs to an external owner. Its
changelog explains what the resulting frame capability means for a reader.
The same change has two descriptions because the reader needs a different
answer in each document. [FDAU roadmap](https://github.com/tvproductions/xplane-fdau/blob/655942eca35780ad43b68ac5ea575379c2c9a6a8/ROADMAP.md) ·
[FDAU changelog](https://github.com/tvproductions/xplane-fdau/blob/655942eca35780ad43b68ac5ea575379c2c9a6a8/CHANGELOG.md)

Backplane's FDAU-informed design carries the same work identity through
decomposition, execution and evidence. Release selection is a separate claim.
For GZ Lite, this means a reader can follow one outcome through its existing
issue, design, verification and release scope without copying its lifecycle
into the roadmap or changelog. [Backplane governance design](https://github.com/tvproductions/superpowers-backplane/blob/787091a145b200086a609e45c07bbe1875e139c3/docs/superpowers-backplane/specs/2026-10-11-fdau-github-governance-design.md)

## What to improve in GZ Lite

| Record | Proposed review standard |
| --- | --- |
| Roadmap | Name the capability the maintainer or adopter will gain. Show the major outcomes, the prerequisite that determines order, and the evidence that would make the milestone complete. Link to the governing work for finer detail. |
| Changelog | Lead with what a published change lets an adopter do or what they must reconcile. Use the release record for drafts and the existing published-only changelog boundary for shipment. |
| Backlog | Use the existing issue or work record for bounded scope, priority, state and acceptance evidence. Roadmap entries link to it when the relationship matters. |
| Handoff | Carry the next action or blocker and link to its authority. Keep release and backlog facts in their owning records so a resumed session can recheck them. |

[GZ Lite roadmap and changelog policy](../../versioning.md#roadmap-and-changelog) ·
[Approved lite artifact boundaries](../../decisions/ADR-0017-001-limit-lite-views-to-their-release-boundaries.md) ·
[Handoff policy](../../engineering/verification-policy.md#handoff-and-resume)

## Walkthrough to review together

1. **Future capability.** Walk the existing template upgrade and rollback
   milestone. A reader should be able to follow the sequence from reviewing
   differences through reconciliation to verified rollback. Identify which
   outcomes are prerequisites and which can proceed in parallel. Use existing
   work links and verified rollback evidence
   as the completion test. [Current roadmap](../../../ROADMAP.md#provide-reviewed-template-upgrade-and-rollback-tooling)
2. **Published capability.** Use GZ Lite 0.25.0 as a writing sample. Its
   changelog describes the generated views and the adopter's rerender step.
   Check whether a reader can quickly find the benefit, any action they need
   to take, and the evidence in the existing release record. Put any proposed
   phrasing in a sample for future entries. [Published changelog](../../../CHANGELOG.md) ·
   [0.25.0 release evidence](../../evidence/2026-12-14-0.25.0-release.md)
3. **Verified work outside a release.** Use the two-lock dependency refresh
   as a control. Its audit, checks and result live in the maintenance record.
   A new release entry appears when independently selected scope includes
   an applicable user-facing change. [Maintenance evidence](../../evidence/2026-12-14-dependency-maintenance.md)
4. **Assess the result.** Ask whether a fresh reader can tell what comes next
   and why, what shipped and how it affects them, and where to verify each
   claim. Start with editorial improvements in the existing owning records.
   Review any proposed change to generated views or record ownership under
   the applicable approved decisions before implementation.
