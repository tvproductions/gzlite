---
id: ADR-0018
title: Isolate update review and recovery
revision: 1
state: Current
decision_date: 2026-12-16
revision_date: 2026-12-16
approved_by: "project maintainer in this conversation"
approved_revision: 1
approval_ref: "#approval-evidence"
---

# Isolate update review and recovery — edition 1

## Scope and context

A reviewer needs to edit a proposed update without touching active instructions.
A later rollback needs the exact state before apply. In the
[update review](../superpowers/plans/2026-12-14-gzlite-roadmap-changelog-review.md),
the saved lock and fragment omitted the changed Codex configuration.
The [design](../superpowers/specs/2026-12-16-reviewed-freshen-design.md) scopes this to an opt-in
adopter update.

## Alternatives

Git history can recover committed files but misses uncommitted edits and
ignored configuration. Saving every original beside the editable proposal
makes cleanup convenient but lets a mistaken edit or deletion destroy recovery.
A separate private snapshot costs storage and requires explicit retention.

## Decision and rationale

Use two separate, checkout-bound locations outside stageable files. The reviewer
chooses a new private directory for proposed changes. The CLI owns recovery
under the checkout's private Git directory, resolved through Git for linked
worktrees. Require a local Git checkout with private storage for this mode.
Never stage these contents, upload them or include them in diagnostic output.

Treat review inputs as untrusted. Derive allowed paths and protected content
from the verified plan. Recompute the result and bind all reviewed changes to
a fingerprint. Persist the exact prior bytes, absence, relevant permissions
and expected resulting digests for the complete write set before mutation.
Use a distinct update identity per apply. Keep the recovery manifest and
content integrity checks independent of the editable review. Protect against
accidental damage and stale plans. A malicious process with the user's own
filesystem authority remains outside this guarantee.

Restore only the latest applicable update, after a separate reviewed preview.
Refuse changed paths, missing evidence or uncertain identity before overwriting
anything. Before undo, persist the same complete snapshot of the updated state.
If undo fails, restore and verify that updated state where safe. Hold a common
checkout lock through mutation and verification. While recovery is pending,
block overlapping GZ Lite writes except explicit recovery. Retain originals
until the owner explicitly retires them. Losing local storage loses this
recovery path.

Preserve [ADR-0011 edition 1](ADR-0011-001-verify-codex-before-accepting-a-migrated-binding.md)
and [ADR-0016 edition 1](ADR-0016-001-separate-codex-activation-from-git.md).
Native preparation and activation stay separately authorized. Never replay
ignored activation files as tracked project changes.

## Consequences and confirmation

Private files may contain sensitive project settings. Refuse unsupported
privacy guarantees. Verify isolation across two worktrees, permission and
space failures, tampering, concurrent edits, process interruption, exact
restoration and discovery after a permitted binding change. Host support
remains unverified until exercised.

## Approval evidence

On December 16, 2026, the project maintainer replied to the Codex request
for separate approval of the merged-candidate design and ADR-0018 edition 1.
The agent transcribed the response verbatim from this conversation.

> I approve the merged-candidate design.
> I approve ADR-0018 edition 1 as written.

The second sentence approves [the exact proposal](approvals/ADR-0018-001-reviewed.txt)
from commit `4a075891f41733652aca35405deda447a6b1e648`, SHA-256
`320c2dfb8fe2e5709b097d2c4d33e113a64934c98bc69d4a464ee89b33ca6a4c`.
This record adds approval metadata and evidence, adjusts the heading and
relative links, and removes the pending approval notice. The decision and
constraints are unchanged.
