---
id: ADR-0013
title: Verify the live lite continuation
revision: 1
state:
decision_date:
revision_date: 2026-12-11
approved_by:
approved_revision:
approval_ref:
---

# Verify the live lite continuation — proposal, edition 1

## Scope and context

A lite adopter can have an active prose continuation in `WORK.md`, structured
execution continuations in `work.json`, and dated handoffs elsewhere. The records
check verifies the generated view. The portable handoff workflow relies on the
project for selection. Neither proves the note an agent just saved is the one the
next session will resume. An adopter with a valid prose continuation and an empty
execution sidecar illustrates the gap. An execution entry requires a referenced
outcome, plan, approval, and tasks.
[Records schema](../../../src/gzlite/records/schema.py) ·
[Records check](../../../src/gzlite/records/commands.py) ·
[Current handoff guidance](../../engineering/verification-policy.md#handoff-and-resume)

[ADR-0005 edition 3](../../decisions/ADR-0005-003-own-lite-management-records-in-the-starter.md)
governs the work view, structured source, and reviewed transfer of authority.
This proposal adds selection and verification to that boundary. GZ Lite owns
the deterministic records operation. gz-skills owns the portable prompts and
delegates to the project's supported workflow. Approved plans, approval
evidence, and existing project-specific workflow owners keep their authority.

## Alternatives

1. Keep local instructions and links as the integration. This preserves every
   layout, but the writer and next reader can still pick different records.
2. Select one live continuation in the existing `WORK.md` document. It can
   identify an existing prose section or an execution entry in `work.json`.
   GZ Lite can resolve either without copying the continuation or requiring
   an adopter to invent an execution record. It must validate both forms.
3. Require a structured execution entry for each live continuation. This gives
   one uniform record shape. Prose-first projects would have to adopt the
   execution model, or the starter would have to loosen its approved schema
   to describe work without a plan, approval, or tasks.

## Proposed decision and design

Choose alternative 2. Keep the selection as project-owned metadata in `WORK.md`
outside the generated region. The metadata identifies a target and carries no
copy of its content. A selected prose section owns its narrative; a selected
execution entry owns its structured continuation and renders into `WORK.md`.
Select a target during reviewed initialization or reconciliation. An existing
adopter may identify its current prose section without moving or re-entering it.
A missing or ambiguous selection is pending. A conflicting existing project
authority must be resolved before cutover.

- **Handoff.** Use a GZ Lite records operation to read the selected target,
  validate the proposed update, and save to that target. Render the generated
  view as part of the same transaction when the source is structured. Preserve
  surrounding prose and use the existing records guard and recovery mechanism.
  Reject changes against a moved target or stale starting state. Preserve an
  independent edit if one appears during the transaction and report the recovery
  state. Record the observed Git branch and revision with the continuation. A
  successful local handoff needs no second copy of the continuation and no
  second confirmation after the reviewed selection.
- **Resume.** Resolve the same selection read-only. Verify the target and the
  affected view and report stale, conflicting, or missing state. Compare saved
  Git observations with the live checkout so a moved branch or commit triggers
  a recheck of affected facts. Git movement alone does not invalidate an
  otherwise usable continuation. A handoff never supplies approval to act.
- **Checkpoints.** Keep a dated checkpoint when the user requests one or the
  governing workflow calls for it. A checkpoint can reference the live record
  and its observed revision. An explicit `resume <path>` can read that
  checkpoint for the invocation. Ordinary sync and release publication follow
  their own authority.

## Consequences

Both selections use the same user prompts. Existing adopters reconcile the
target once and preserve their current notes and history. The published
sidecar schema and the records checks for unconfigured projects keep their
existing behavior. This adds a supported lite workflow, so it is minor work.
Propose it for the pending 0.21.0 scope, whose published baseline is 0.20.2.

## Confirmation

Exercise the installed workflow with invented lite projects representing a
prose-first continuation and a structured execution record. Verify that a
handoff and a fresh resume agree, a later archive leaves the selected source
in place, and structured save and render recover from an interrupted write.
Verify that ambiguous targets fail before any write, competing edits survive,
checkout drift is reported, and ordinary handoff performs no Git sync.
Qualify the routing against the selected gz-skills source.

## Approval evidence

Pending separate explicit approval of ADR-0013 edition 1 and review of the
workflow design above.
