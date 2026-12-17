# Review a merged template update and reverse it safely

**Approved December 16, 2026.** The maintainer approved the design at
`4a075891f41733652aca35405deda447a6b1e648` and separately approved
[ADR-0018 edition 1](../../decisions/ADR-0018-001-isolate-update-review-and-recovery.md#approval-evidence).
[Implementation plan](../plans/2026-12-16-reviewed-freshen.md) ·
[Pending release scope](../../evidence/2026-12-16-0.26.0-release.md)

## Outcome and scope

An adopter can inspect the complete change, resolve conflicting instructions
away from live files, approve exact bytes and later undo a successful update.
In the [fixture review](../plans/2026-12-14-gzlite-roadmap-changelog-review.md),
apply saved green but activated amber. It also changed the tracked Codex
configuration without saving that file's original bytes.

Start with the Python 3.14 CLI and existing Git adopters with a known
`.gzlite` lock and current fragment path. Support text reconciliation for
`AGENTS-gzlite.MD` only. Include every other planned change in review and
recovery. Keep existing `freshen` behavior without these options, legacy
`migrate`, generated lite views and project-owned instructions unchanged.
Exclude arbitrary file merging, dependency changes and plugin installation.

## Approaches

A comparison alone makes reviewers reconstruct the result by hand. Per-conflict
CLI choices suit simple settings but make combining paragraphs awkward.
The selected editable candidate costs an extra directory and review pass.
It lets reviewers use their editor and inspect the exact result before apply.

## What an adopter does

Run the verified target CLI. These are proposed invocations. ROOT is the
adopter, SHA the full published target revision and DIR a new private
directory outside the project. Each command addresses the same checkout.

```text
gzlite freshen --project ROOT --starter-ref SHA --candidate DIR
gzlite freshen --project ROOT --starter-ref SHA --review DIR
gzlite freshen --project ROOT --starter-ref SHA --review DIR --apply --fingerprint HASH
gzlite rollback --project ROOT --update ID
gzlite rollback --project ROOT --update ID --apply --fingerprint UNDO_HASH
```

1. Export once. Create only DIR and its contents. Refuse existing destinations.
   Present the original, local, target and proposed files side by side in
   separate subdirectories. Record absences explicitly. List creates, changes,
   deletions, retained backups, host effects and blockers. Keep file content
   in private files. Standard output gives paths, status and counts.
2. Review the proposed fragment in an editor. For each conflict show the
   alternatives in a marked block with a stable identifier. For example,

   ```text
   AGENTS-gzlite.MD    conflict 1    apply blocked
   original    Fixture setting = blue
   local       Fixture setting = green
   target      Fixture setting = amber
   ```

   Replace the block with the desired text, including a combination if needed.
   Review the full difference from local. Keep project authorities intact.
3. Review recomputes the plan. A clean review gives a deterministic fingerprint
   for the exact proposed result. Unresolved blocks or invalid files return
   a blocked result with no usable fingerprint. A reviewer may revise and
   rerun review. No review command writes to ROOT.
4. Apply rechecks the fingerprint and prints the update ID, saved recovery
   location, changed paths and verification results. No changes means no
   update ID. Undo has its own preview and fingerprint. A changed input
   requires fresh review. No force option bypasses a refusal.

## Merge and trust boundaries

Use the exact historical fragment rendered with the recorded source, revision
and policy mode. Verify the target tag, revision and bundle. Block missing or
ambiguous originals, unsupported legacy paths, missing local fragments and
invalid text. Never substitute the current template for unknown history.

Compare UTF-8 lines with normalized CRLF for matching. Preserve unchanged
local bytes, use local line endings for inserted lines and block ambiguous
mixed line endings. Use deterministic base-relative edits. Combine disjoint
changes, collapse identical edits, and flag incompatible overlapping edits,
different insertions at one position and deletion versus modification.
Ambiguous alignment requires review. Reject leftover generated delimiters.
The reviewer owns meaning and policy compliance.

| Original | Local | Target | Proposed result |
| --- | --- | --- | --- |
| blue | blue | amber | amber |
| blue | green | blue | green |
| blue | amber | amber | amber |
| blue | green | amber | Block pending explicit resolution |

Use the existing planner for lock, pins, host settings and backups. Those
outputs are fixed. Block on a locally adapted policy or other managed content
that would be replaced without reconciliation. Preserve unrelated settings
and the selected lane. Keep the existing saved-copy behavior for edited
fragments. Recheck status after apply and disclose intentional differences
from the stock template. Never report a locally merged fragment as pristine.

Derive path membership from the planner. Refuse extra, missing, linked,
aliased or escaping files, changed reference copies and edits outside the
proposed fragment. Recompute protected policy source references and reject
changes to them. Bind checkout identity, both revisions, plan format, all
observed inputs including absence, operations, final bytes and native intent
to the review. Recheck before mutation and at each write. A directory or
fingerprint alone confers no permission to install or activate anything.

Use the existing Python 3.14 standard-library path checks. The new
[`Path.info` cache](https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.info)
can reduce repeated filesystem calls during enumeration. Keep fresh
`lstat` and byte checks at review and write boundaries because a cached
file type can outlive a replacement. Add no runtime dependency.

## Recovery and verification

Follow ADR-0018. Persist and verify recovery before writing. Include the lock,
tracked host settings, fragment, saved copies, deletions and created directories.
Record progress durably before each mutation. Before undo, snapshot the
entire updated state too. A caught write or guarded discovery failure in
either direction restores the state at the start of that operation, including
the working updated files if undo failed. Verify that restoration again.
If reversion or discovery fails, keep both snapshots and mark recovery pending.

Use `gzlite rollback --project ROOT --pending` to preview recovery after an
interruption. Add `--apply --fingerprint HASH` to restore the state at the
start of the interrupted operation. Read the operation direction from the
private record. Require every affected path to match a known before or after
state. Preserve unknown edits and report them for manual reconciliation.
Never remove the pending marker until restoration and required checks pass.

All current CLI writers to the managed files use the same checkout lock.
While pending, refuse apply for configure, localize, migrate, both freshen
modes, ordinary rollback and overlapping Codex activation changes. Allow
read-only inspection and the designated recovery path. Reject a new update
if separate Codex recovery is already pending. Older executables cannot
enforce this guard. Warn against switching versions mid-recovery.

Undo checks the whole expected post-update state before writing. Restore
previous bytes and modes, recreate removed files, remove only unchanged files
created by the update and prune only empty directories it created. Leave
unrelated work intact. Verify the restored tree against the snapshot. Keep
recovery evidence after undo and reject a second undo. Never reset Git.

Use existing Codex readiness checks in both directions where the binding
changes. Verify the destination before switching and fresh discovery afterward.
Keep checkout-local activation under its own authorized procedure. Report
configuration, installed behavior, discovery and pending work separately.
A successful file operation alone cannot establish installation readiness.

## Evidence and release boundary

Exercise the four cases twice, disjoint and overlapping prose, stale review,
changed candidate, missing history, protected files, path attacks, low disk,
interruption and rollback after a successful apply. Include a changed tracked
Codex file and a later user edit that must block undo without partial writes.
Check clean installed CLI behavior, prior CLI compatibility and preservation
of unrelated files. Reuse existing freshen, fingerprint and write boundaries.
Leave internal decomposition and test organization to the builder.

Fixture results can precede the [current procedure pilot](https://github.com/tvproductions/gzlite/blob/v0.26.0/ROADMAP.md#complete-an-authorized-real-adopter-pilot).
[Tooling acceptance](https://github.com/tvproductions/gzlite/blob/v0.26.0/ROADMAP.md#provide-reviewed-template-upgrade-and-rollback-tooling)
still requires a separately authorized real update, rollback and working
installation evidence. No pilot or release is selected by this document.
The compatible new CLI would be minor work from 0.25.0 if selected.
