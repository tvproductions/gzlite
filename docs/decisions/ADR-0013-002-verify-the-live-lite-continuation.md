---
id: ADR-0013
title: Verify the live lite continuation
revision: 2
state: Current
decision_date: 2026-12-11
revision_date: 2026-12-11
approved_by: Jeffry Babb
approved_revision: 2
approval_ref: "#approval-evidence"
---

# ADR-0013 edition 2 — Verify the live lite continuation

## Scope and context

A lite adopter can have an active prose continuation in `WORK.md`, structured
execution continuations in `work.json`, and dated handoffs elsewhere. The records
check verifies the generated view. The portable handoff workflow relies on the
project for selection. Neither proves the note an agent just saved is the one the
next session will resume. An adopter with a valid prose continuation and an empty
execution sidecar illustrates the gap. An execution entry requires a referenced
outcome, plan, approval, and tasks.
[Records schema](../../src/gzlite/records/schema.py) ·
[Records check](../../src/gzlite/records/commands.py) ·
[Current handoff guidance](../engineering/verification-policy.md#handoff-and-resume)

[ADR-0005 edition 3](ADR-0005-003-own-lite-management-records-in-the-starter.md)
governs the work view, structured source, and reviewed transfer of authority.
This proposal adds selection and verification to that boundary. GZ Lite owns
the deterministic records operation. gz-skills owns the portable prompts and
delegates to the project's supported workflow. Approved plans, approval
evidence, and existing project-specific workflow owners keep their authority.

## Precedents

Beads passes work between agents by stable issue ID. Its claim operation
resolves competing claims atomically. Git can update a reference only when it
still matches the value the caller read. Use those two patterns with the
existing records transaction. A continuation should carry enough context for
a fresh session to proceed, applying the same restart test used for Codex
execution plans.
[Beads handoff and claims](https://github.com/gastownhall/beads/blob/main/docs/multi-agent/coordination.md#handoff-patterns) ·
[Git reference updates](https://git-scm.com/docs/git-update-ref) ·
[Codex execution plans](https://developers.openai.com/cookbook/articles/codex_exec_plans)

## Alternatives

1. Keep local instructions and links as the integration. This preserves every
   layout, but the writer and next reader can still pick different records.
2. Select one live continuation in the existing `WORK.md` document. It can
   identify an existing prose section or an execution entry in `work.json`.
   GZ Lite can resolve either without copying the continuation or requiring
   an adopter to invent an execution record. It must validate both forms.
3. Require a single structured continuation in `work.json`. Reusing an
   execution entry requires its plan, approval, and tasks. A smaller, dedicated
   entry would give one storage shape for all continuations, with a schema
   change and a migration for prose-first adopters.

## Decision and design

Choose alternative 2. Keep the selection as project-owned metadata in `WORK.md`
outside the generated region. The metadata identifies a target and carries no
copy of its content. A selected prose section owns its narrative; a selected
execution entry owns its structured continuation and renders into `WORK.md`.
Select a target during reviewed initialization or reconciliation. An existing
adopter may identify its current prose section without moving or re-entering it.
A missing or ambiguous selection is pending for a project that adopts this
workflow. Report the selection problem and stop before saving or choosing a
dated checkpoint by recency. Resolve conflicting authority before cutover.

- **Inspect.** GZ Lite reports the resolved target's identity, source location,
  and a revision token bound to that selection and the bytes the caller read.
- **Handoff.** Submit the inspected identity and revision token with the update.
  Under the existing checkout guard, GZ Lite validates that the selection and
  starting bytes still match before it writes. Render the view in the same
  transaction when the source is structured. Preserve other prose and recover
  through the existing journal. Read back the saved continuation and return its
  identity and saved revision as evidence of success. Save the next action or
  blocker, observed Git state, and links to existing evidence or authority.
- **Resume.** Resolve the same selection read-only and return its identity,
  saved revision, and next action or blocker. Verify the target and relevant
  view. Report conflicts, missing state, or unresolved recovery. Git branch
  or commit drift triggers a recheck of affected facts. Recheck authority at
  its source before acting on the continuation.
- **Checkpoints.** Keep a dated checkpoint when the user requests one or the
  governing workflow calls for it. A checkpoint can reference the live record
  and its observed revision. An explicit `resume <path>` can read that
  checkpoint for the invocation. Ordinary sync and release publication follow
  their own authority.

## Consequences

Both selections use the same user prompts. Existing adopters reconcile the
target once and preserve their current notes and history. The published
sidecar schema and the records checks for unconfigured projects keep their
existing behavior. The transaction guarantee is local to one checkout. Cross-
checkout reconciliation uses the project's Git workflow. This adds a supported
lite workflow, so it is minor work. Propose it for the pending 0.21.0 scope,
whose published baseline is 0.20.2.

## Confirmation

Exercise the installed workflow with a prose continuation and a structured
execution entry. After a handoff, a fresh resume must report the same target,
saved revision, and next action or blocker. Test two sessions that read the same
revision. After one saves, the other receives a conflict before writing, and
the first update survives. Verify that missing or ambiguous targets do not
fall back to a later archive, interrupted save and render can be recovered, Git
drift requires rechecking affected facts, and ordinary handoff performs no sync.
Qualify routing against the selected gz-skills source.

## Approval evidence

On December 11, 2026, Jeffry Babb responded in the GZ Lite publisher's Codex
conversation after being shown the continuation handoff and asked separately
about the workflow design and ADR-0013 edition 2. The maintainer wrote:

> approve the 0.21.0 release. approve the workflow design, approve the ADR-0013 edition 2 as written

The [reviewed proposal](https://github.com/tvproductions/gzlite/blob/e12880eccb251c4904be78327d1dee47156d4cff/docs/superpowers/specs/ADR-0013-002-verify-the-live-lite-continuation.md)
has SHA-256 `e08b1e2540534307820dab590d965c49046067b0ff2f43e70e84444dbbb15a56`.
The Current record adds approval metadata and evidence and updates headings and
links for its new location. The approved choice and constraints are unchanged.

## Amendment history

Edition 2 makes the read, save, and resume contract verifiable. It succeeds the
[unapproved edition 1 proposal](../superpowers/specs/ADR-0013-001-verify-the-live-lite-continuation.md).
