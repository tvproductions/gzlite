# Resume the adoption review and handoff backlog

## Resume point

Start with the [outstanding rehearsal](../requirements/brownfield-adoption.md#rehearsal-results)
and [open review step](../superpowers/plans/2027-01-01-adoption-review.md#4-rehearse-transfer-and-recovery).
On resume, recheck the pilot's live owners and scope read-only. Compare them
with the proposed transfer below. Produce a list of disputed facts, omissions
and the maintainer who can resolve each. Keep the old authorities in control.
The pilot needs owner review before transfer and a fresh independent reviewer
before qualification. The previous disposable copies have been removed.

## What changed since the publication handoff

The maintainer accepted the [four bounded criteria](../requirements/brownfield-adoption.md#accepted-criteria)
against the linked PRD edition, reviewed the three results and agreed to
verify the maintainer, bind the decision to the reviewed revision and confirm
the source inventory. The [read-only command](../adoption-workflow.md#verify-workflow-adoption)
implements those results. Git SSH approval with an external maintainer list
is the initial implementation choice. Check the pilot's approval practice
before relying on that reader. A maintainer still compares tagged behavior
with the approved result.

- The pilot owner map remains a proposal. Preserve approved requirements and
  the draft PRD separately. Reconcile backlog and roadmap facts with their
  owners. Keep release scope and publication decisions with the maintainer,
  retain draft changelog wording and leave deferred launch work visible.
  The clean-copy preview stopped for a reviewed changelog transfer.
- The user challenged the proposed move of the pilot handoff. Preserve its
  existing path. The user requested [three backlog items](../../ROADMAP.md#resume-from-a-handoff-in-a-fresh-session)
  after reviewing the fresh-agent experiment. The experiment recovered two
  omitted issues by comparing revisions. Use that failure as a public control
  with invented facts. A design-only approval must stop the next agent before
  implementation. Distinguish decisions, preferences, recommendations and
  open questions.
- The proposed `HANDOFF.md` default is backlog work. The
  [current decision](../decisions/ADR-0013-002-verify-the-live-lite-continuation.md#decision-and-design)
  still selects the live continuation in `WORK.md`. Review compatibility with
  existing paths, the six sidecars and stale-write protection before changing
  that contract. The user asked for backlog capture. Implementation scope
  and any required decision edition need separate review.

## Save point and checks

Observed January 1, 2027 at 21:04 UTC on `main`. Before this save HEAD and
fetched `origin/main` agreed at `f4881fb`. The working tree held the review
command, record validation refactor, focused tests, adoption instructions,
mirrored template, requirements, plan and roadmap. This handoff accompanies
that work. Resolve its commit with `git log -1 --format=%H -- <this-path>`
and compare the live branch, remote and checks before relying on them.

The [review plan](../superpowers/plans/2027-01-01-adoption-review.md#evidence-and-limitations)
records the focused verification. The pilot rehearsal remains partial and Heavy
qualification is outstanding. The [previous handoff](2027-01-01-184358Z-gzlite-0.33.0-publication-handoff.md)
also identifies an inherited interpreter override in the simulator push check.
Keep that separate CI correction open. The local skill binding trails the
release bundle. Verify discovery before using newer skills.

Published baseline **0.33.0**. The mandatory workflow requirement proposes
**0.34.0**. Release selection remains open. Preserve the independent platform
checks and deferred work on the [roadmap](../../ROADMAP.md). Recheck current
priorities and acceptance before selecting further work.
