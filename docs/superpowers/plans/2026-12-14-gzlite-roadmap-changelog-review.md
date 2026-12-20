# GZ Lite roadmap and changelog review

**Status** The maintainer approved the editorial changes and separate pilot checkpoints on December 16, 2026.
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

## Editorial guidance

| Record | Review standard |
| --- | --- |
| Roadmap | Name the capability the maintainer or adopter will gain. Show the major outcomes, the prerequisite that determines order, and the evidence that would make the milestone complete. Link to the governing work for finer detail. |
| Changelog | Lead with what a published change lets an adopter do or what they must reconcile. Use the release record for drafts and the existing published-only changelog boundary for shipment. |
| Backlog | Use the existing issue or work record for bounded scope, priority, state and acceptance evidence. Roadmap entries link to it when the relationship matters. |
| Handoff | Carry the next action or blocker and link to its authority. Keep release and backlog facts in their owning records so a resumed session can recheck them. |

[GZ Lite roadmap and changelog policy](../../versioning.md#roadmap-and-changelog) ·
[Approved lite artifact boundaries](../../decisions/ADR-0017-001-limit-lite-views-to-their-release-boundaries.md) ·
[Handoff policy](../../engineering/verification-policy.md#handoff-and-resume)

## Review method

1. **Future capability.** Walk the existing template upgrade and rollback
   milestone. A reader should be able to follow the sequence from reviewing
   differences through reconciliation to verified rollback. Identify which
   outcomes are prerequisites and which can proceed in parallel. Use existing
   work links and verified rollback evidence
   as the completion test. [Current roadmap](https://github.com/tvproductions/gzlite/blob/v0.26.0/ROADMAP.md#provide-reviewed-template-upgrade-and-rollback-tooling)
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

## Review findings, December 16

**Start with the upgrade and rollback milestone.** The roadmap puts the
real-adopter pilot first. The tooling entry also asks for a pilot. A reader
cannot tell whether to wait for access to the adopter before starting work.
The [current procedure](../../updating.md#canonical-sequence) already describes
the three inputs. We can test a preview on an invented conflict independently
of access to a real project.

### What the reference projects show

- **FDAU makes the dependency visible.** In the pinned [roadmap](https://github.com/tvproductions/xplane-fdau/blob/655942eca35780ad43b68ac5ea575379c2c9a6a8/ROADMAP.md),
  frame validation (C3.5) depends on a frame record (C3.4). The
  [backlog](https://github.com/tvproductions/xplane-fdau/blob/655942eca35780ad43b68ac5ea575379c2c9a6a8/BACKLOG.md)
  marks C3.4 verified and C3.5 specified with zero of four checks complete.
  Its active-child line still names C3.4. A resumed session needs the
  remaining-work section to see what follows. The [changelog](https://github.com/tvproductions/xplane-fdau/blob/655942eca35780ad43b68ac5ea575379c2c9a6a8/CHANGELOG.md)
  explains the benefit in terms of preserved sample and observation order.
  Borrow that wording technique. FDAU's unreleased section belongs to its own
  publication practice.
- **Backplane bounds a completion claim.** The [governance design](https://github.com/tvproductions/superpowers-backplane/blob/787091a145b200086a609e45c07bbe1875e139c3/docs/superpowers-backplane/specs/2026-10-11-fdau-github-governance-design.md#worked-example)
  illustrates why installation and discovery need separate proof. The real
  [issue #31](https://github.com/tvproductions/superpowers-backplane/issues/31)
  records which scenarios ran against which Superpowers versions. It closes
  the governance work while leaving live Project capture and production
  recovery outside the evidence. GZ Lite can link those limits from its
  existing issues without adopting Backplane's tracker structure.
- **GZ Lite already has a local example.** [Issue #1](https://github.com/tvproductions/gzlite/issues/1#issuecomment-7716164845)
  closed after scorer integration. The [measurement](../../evidence/2026-12-14-gz-mindload-qualification.md)
  found 55 functions over 15, with a maximum of 34. The
  [follow-up](https://github.com/tvproductions/gzlite/blob/v0.27.0/ROADMAP.md#reduce-measured-cognitive-complexity)
  assigns the maintainer the remaining work and a release-preflight review.

### Editorial examples

**Roadmap sample — Review and reverse a template update**

> An adopter can see which local edits an update would affect before changing
> files. First compare the recorded original, local edits and target output.
> Demonstrate that a conflicting edit stays untouched until the adopter
> resolves it. Then apply a reviewed update and show that rollback restores
> the original files, settings, provenance and working installation.
>
> Fixture work can begin immediately. The adopter owner can independently
> authorize a pilot of the current procedure. To accept the tooling, repeat
> the update and rollback with real edits under that project's authority
> and link the evidence from the governing work.

**Changelog sample — 0.25.0**

> Generated lite roadmaps keep unfinished outcomes and open deferrals in
> view. Generated changelogs show published releases only. If you already
> use lite records, [review and rerender the views](../../adoption-workflow.md#adopt-the-lite-management-records).
> Your existing sidecars and archived provenance remain available.

The [release evidence](../../evidence/2026-12-14-0.25.0-release.md) supports
that sample. The [two-lock refresh](../../evidence/2026-12-14-dependency-maintenance.md)
has its own verification and no selected release. It stays in maintenance
history. Neither sample changes the published entry or selects new scope.

### Decision

The [roadmap](https://github.com/tvproductions/gzlite/blob/v0.26.0/ROADMAP.md#complete-an-authorized-real-adopter-pilot)
separates evidence for the current procedure from acceptance of future
tooling. One project may host both trials if its authorization covers both.
The editorial decision grants no permission to run either pilot.

### Fixture review, December 16

The current `gzlite freshen` preview identifies an edited file. It does
not distinguish a conflicting line from a local change the target also made.
This matters because applying the plan replaces the active instructions.

Using the [freshen test harness](../../../tests/test_freshen.py) at
`ccb84411cfc2ca29699e80f9892705aa7b9f9715`, render a disposable Codex
adopter from the 0.21.0 fixture. Append `Fixture setting = blue` to the
in-memory historical fragment and vary that line in the working file and
target renderer. Use the harness's simulated release lookup. Other lines
also differ between releases, so agreement below refers only to this line.

| Original | Local | Target | Change to the setting | Preview for the fragment |
| --- | --- | --- | --- | --- |
| blue | blue | amber | Template only | No edited copy planned |
| blue | green | blue | Adopter only | Edited copy planned |
| blue | amber | amber | Both chose amber | Edited copy planned |
| blue | green | amber | Conflicting choices | Edited copy planned |

Two previews per case produced identical output and preserved every file
byte. None showed the three values. In the conflict case a subsequent edit
to violet invalidated the fingerprint. After restoring green and reviewing
a fresh preview, apply made amber active and saved an exact copy of green.
The [migration guide](../../migrating-from-gz-starter.md) now explains how
to review this replacement.

### Recovery after a successful apply

In a repeat of the green versus amber case, compare every pre-existing file
with its bytes after apply, then check each `saved_to` copy against the
original. Three files changed. The saved copies matched the old lock and
instructions exactly. The fixture's tracked `.codex/config.toml` also changed,
but the saved set contained no copy of its previous contents. Restoring just
the two saved files would leave the new host configuration in place.
This result covers the simulated tracked configuration only. Checkout-local
activation has [separate recovery requirements](../../decisions/ADR-0016-001-separate-codex-activation-from-git.md).

All 60 freshen tests passed, including recovery from an interrupted apply.
Reversing a successful update and verifying a working installation remain
open. Neither real-adopter checkpoint was exercised.

**Next design question.** How should a reviewer resolve a conflict while
keeping project rules active? Test the four cases above against the proposed
preview. Require an explicit choice for green versus amber, preserve green
when only the adopter changed it, and avoid asking for a choice when the
two sides agree. Review the resolution and rollback design before changing
the CLI.

## December 20 adopter guidance correction

The published artifact policy already assigns future outcomes, execution,
verification and published history to their existing owners. Adopters needed
explicit guidance on release scope, confidence horizons, and how to repair a
document that mixes those claims. The correction updates both lanes' guidance
and generated instructions, works through an invented import example, and
uses the publisher roadmap to demonstrate the same structure. Existing record
formats and generated views apply under
[ADR-0017 edition 1](../../decisions/ADR-0017-001-limit-lite-views-to-their-release-boundaries.md).

The published baseline is [v0.30.0](https://github.com/tvproductions/gzlite/releases/tag/v0.30.0)
at `fc7e640269ba9444f4c1b262b288af8024fb44e1`. The compatible clarification
fits the [pending 0.31.0 minor](2026-12-09-muse-harness.md#selected-documentation-work)
governed by the Muse workspace guidance. Adoption work in individual
repositories stays with their project owners. Acceptance for this correction
requires distinct roles in the policy, a navigable reconciliation procedure for
both lanes, and the same instructions in generated output and the built wheel.

GZ Go Lite's [parity guide](https://github.com/tvproductions/gzglite/blob/405cd0149e4b0df02315cb7d42945cfdf1b4062b/docs/feature-parity.md)
at `405cd0149e4b0df02315cb7d42945cfdf1b4062b` describes planned adopter and
release contracts. Equivalent roadmap and release guidance applies when that
tier writes its adopter instructions. The example works independently of
runtime and carries no CLI or state requirement.

The ecosystem consistency check compared the unreleased policy from this
worktree (base `392b98f1ebfdfec2d2f3db996c82ccf0161b329e`, policy Git blob
`8311b532673ec381fbad349ddfd06b41ee05b3d7`) with the companion release
policies and changelogs. Backplane's binding keeps its issue-based release
authority and already describes the published-only boundary. gz-skills'
binding still directs pending changelog entries. Both reviewed changelogs
have empty Unreleased headings. The companion owners can reconcile those
bindings and views in their own release work. Recheck the final source before
claiming published alignment.
[gz-skills policy](https://github.com/tvproductions/gz-skills/blob/e46fc8c0d1f68ae43f6b13e3bd1819e4dcabe590/docs/release-policy.md) ·
[Backplane policy](https://github.com/tvproductions/superpowers-backplane/blob/6e602b41c2f7c4807117edace356e142471b1676/docs/release-policy.md)

Focused adopter tests, Ruff lint and format, ty, resource parity, and bundle
validation passed. The wheel contains the exact updated instruction fragment
and the source distribution contains the roadmap template. The version
mirrors and runtime identify 0.30.0. Release acceptance for 0.31.0 is pending.
