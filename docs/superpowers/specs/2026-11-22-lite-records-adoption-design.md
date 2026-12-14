# Lite records adoption — feature design for review

[ADR-0017 edition 1](../../decisions/ADR-0017-001-limit-lite-views-to-their-release-boundaries.md)
governs the current roadmap and changelog views. The original excerpts below
record the initial cutover and `Unreleased` behavior. Use the
[adoption workflow](../../adoption-workflow.md#adopt-the-lite-management-records)
for current reconciliation and rendering.

This proposed workflow implements
[ADR-0005 edition 3](../../decisions/ADR-0005-003-own-lite-management-records-in-the-starter.md)
for every lite adopter. GZ Lite supplies six tracked root Markdown files,
their six tracked JSON sidecars in `.gzlite/records/`, local validation
and safe regeneration. The adopter edits and commits the records, approves
its plans and verifies authority transfers. Every published changelog entry
must have exactly one JSON record before brownfield adoption can complete.

The ADR selected one JSON sidecar per document over parsing changelog prose
as the structured source or relying on issue storage. This design uses local
records and allows GitHub issues to supply intake, evidence and optional views.
The proposed first delivery covers the twelve local paths. GitHub Issue
Artifact qualification, typed commit records and lite-to-heavy transfer
have separate scope.

The [roadmap](../../../ROADMAP.md#lite-management-records-and-follow-through)
classifies the first delivery as a compatible minor after published 0.18.2.
Select the version with the release scope. This design requires review and
approval before implementation planning.

## Walkthrough 1 — Start a lite project

Paper Finch is an invented Python tool that exports a reading list. All Paper
Finch names, IDs (including `B-CSV`), issue numbers, approvals and release
values in the walkthroughs are fixture data. Use the same distinction in
tests and examples. GZ Lite’s actual feature and release decisions belong
to its existing roadmap and approval records.

The Paper Finch maintainer selects **lite** with `gz-skills:gzs-project-setup`. That skill owns
`.gz-skills/settings.json` and records `{"schema_version":1,"profile":"lite"}`.
Host configuration follows the existing starter runbook. A missing or null
profile reports `PENDING profile selection`. Heavy follows its own workflow.
An invalid profile or a conflicting project authority such as gzkit stops the
records command with the existing setup diagnostic.

The example uses the adopter's locked development environment. The commands
and reports below describe the proposed interface.

```text
$ uv run --locked gzlite records init --project . --namespace paper-finch --plan ../finch-records.json
CREATE  REQUIREMENTS.md  BACKLOG.md  ROADMAP.md  WORK.md  RELEASES.md  CHANGELOG.md
CREATE  .gzlite/records/{requirements,backlog,roadmap,work,releases,changelog}.json
REVIEW  ../finch-records.json
PLAN    sha256:<full digest printed by the command>
PENDING records apply and Git verification
```

The brace list represents six separate paths. The preview writes only the
requested review file. With no seed input, all six sidecars contain empty
`records` arrays. Each rendered file starts with its title and an empty
generated view. A new changelog starts with `# Changelog` and renders
`## Unreleased` inside its marked view. The maintainer reviews the proposed
local bytes and runs:

```text
$ uv run --locked gzlite records init --project . --apply ../finch-records.json --expect-sha256 <digest>
APPLIED 12 paths
PENDING Git verification
```

An adopter can use `--seed <directory>` during preview to supply the six
complete sidecars instead. This lets a project review a populated candidate
before creation. The following table shows every nonempty record in the Paper
Finch candidate. The common namespace is `paper-finch`. References shown as
IDs expand to the two-field objects defined below. An omitted list is empty
and an omitted nullable field is null. The plan and approval in this example
are exact references to invented, already approved project files.

| Sidecar and view | What the maintainer enters | Generated Markdown excerpt |
| --- | --- | --- |
| `requirements.json` → `REQUIREMENTS.md` | `R-CSV`, title “Export a reading list as CSV”, statement “Readers can export their reading list as CSV”, authority and approval at pinned sources, constraint “UTF-8”, criterion `C-HEADER` “First row is title,author” | `- R-CSV — Export a reading list as CSV`; shows the statement, UTF-8, criterion and the PRD source |
| `backlog.json` → `BACKLOG.md` | `B-CSV`, title “CSV export”, kind `outcome`, objective “Emit a UTF-8 reading list”, in scope “Header and rows”, out of scope “CSV import”, criterion `C-ROWS` “One row per book”, coverage of `R-CSV/C-HEADER` with contribution “Writes header”, sole contribution, priority `normal`, state `active`, lifecycle evidence pointing to the execution start record | `- B-CSV — CSV export [active, normal]`; shows scope, criterion and coverage |
| `roadmap.json` → `ROADMAP.md` | `M-EXPORT`, title “Portable exports”, capability “Move reading lists between tools”, outcome `B-CSV`, forecast `V-FIRST`, deferral for “CSV import” with reason “First release is export-only” and revisit “After first-release feedback” | `- M-EXPORT — Portable exports`; shows the forecast and deferral |
| `work.json` → `WORK.md` | `W-CSV`, selects `B-CSV`; pinned plan and approval; task `T-ROWS` “Write export rows”, state `in-progress`; continuation “Run export unittest after adding rows” | `- W-CSV — B-CSV`; shows task progress and continuation |
| `releases.json` → `RELEASES.md` | `V-FIRST`, state `selected`, version `0.1.0`, baseline null, impact `minor`, rationale “First usable export”, selected outcome `B-CSV`, gate `G-EXPORT` “Verify header and rows”, verdict `UNKNOWN`, publication null | `- V-FIRST — 0.1.0 (selected)`; shows first-release scope and the outstanding gate |
| `changelog.json` → `CHANGELOG.md` | `C-CSV`, category `added`, summary “Add CSV export for reading lists”, work `B-CSV`, release and origin null, position 1 | `- Add CSV export for reading lists` under Unreleased → Added |

For example, this is `.gzlite/records/work.json`. The two digest
strings stand in for hashes of the example's approved plan and approval.
A real seed uses the observed hashes.

```json
{
  "format": "gzlite-records/v1",
  "artifact": "work",
  "namespace": "paper-finch",
  "records": [
    {
      "id": "W-CSV",
      "type": "execution",
      "outcome": {"namespace": "paper-finch", "id": "B-CSV"},
      "plan": {
        "locator": "docs/plans/csv.md",
        "revision": "sha256:1111111111111111111111111111111111111111111111111111111111111111",
        "record_id": null,
        "availability": "available"
      },
      "approval": {
        "locator": "docs/plans/csv-approval.md",
        "revision": "sha256:2222222222222222222222222222222222222222222222222222222222222222",
        "record_id": null,
        "availability": "available"
      },
      "tasks": [
        {"id": "T-ROWS", "statement": "Write export rows", "state": "in-progress"}
      ],
      "blockers": [],
      "evidence": [],
      "continuation": "Run export unittest after adding rows"
    }
  ]
}
```

After ordinary edits to the empty sidecars, the maintainer uses the render
workflow below to get the same views. The generated section of `WORK.md`
looks like this, with its SHA-256 field abbreviated:

```markdown
# Work

Pair on the first export fixture.

<!-- gzlite:records:v1 work sha256=<64 lowercase hex digits> -->
- W-CSV — B-CSV
  - Plan and approval: [pinned source references]
  - T-ROWS — Write export rows [in-progress]
  - Continuation: Run export unittest after adding rows
<!-- /gzlite:records:v1 work -->
```

The maintainer commits the twelve paths through their normal Git process and
runs `records check --project . --require-tracked` in a separate clean
checkout. The check reports valid records, current views and all twelve paths
tracked. Repeating init preview reports `NO CHANGES`. It creates no plan
when nothing needs writing. The existing adoption record captures these
observations with the applicable adopter gates. The outstanding release gate
remains `UNKNOWN`.

## Walkthrough 2 — Bring existing work into lite

In an alternative Paper Finch checkout, issue #12 owns CSV export scope and
priority. Issue #15 depends on #12 and tracks sharing exported files. The
approved PRD defines the CSV header. The maintainer keeps the existing heading
and discussion in `BACKLOG.md`. The existing changelog has one published
0.1.0 entry, “Add plain-text export”, and one unreleased entry, “Add CSV
export for reading lists”. The maintainer uses six populated seed sidecars,
a complete changelog inventory and a reviewed transfer map as preview
inputs.

| Source before apply | Destination after verified transfer | Evidence and retained history |
| --- | --- | --- |
| Issue #12 scope, criteria, lifecycle and priority | `B-CSV` fields in `backlog.json` | Preserve issue ID, URL, body and discussion. The issue disposition identifies the destination and retired fields. |
| #15 and its dependency on #12 | A new `B-SHARE` backlog record whose `depends_on` includes `B-CSV` | Retain both issue identities and their historical relationship. Record dispositions for both issues if both are active authorities. |
| `docs/PRD.md`, approved CSV section | PRD remains the wording authority. `R-CSV` owns the local identity and pinned governing reference. | Keep the PRD and approval in Git. Record the exact pinned content. |
| Existing milestone scope and next-release selection | `M-EXPORT` forecasts progress in `roadmap.json`. `V-NEXT` selects 0.2.0 with published baseline `V-OLD` in `releases.json`. | Preserve the old planning document and milestone discussion. In the old authority identify the transferred fields and link their new owners. |
| Approved export plan and its execution checklist | Plan and approval remain governing sources. `W-CSV` owns execution progress and continuation. | Keep the approved plan and checklist history. Mark the old progress fields historical and link `W-CSV`. |
| Published 0.1.0 changelog entry | `C-TEXT` in `changelog.json` references `V-OLD` in `releases.json`. | Keep the exact prior file retrievable. The entry keeps its wording and appears once under 0.1.0 in the generated view. |
| Existing unreleased changelog entry | `C-CSV` in `changelog.json` has a null release reference. | Preserve its wording and show it once under Unreleased. |

```text
$ uv run --locked gzlite records init --project . --namespace paper-finch --seed ../finch-seed --transfer ../finch-map.json --plan ../finch-transfer.json --inspect-dir ../finch-inspection
MAP     issue #12 lifecycle, priority, scope, criteria -> backlog.json B-CSV
MAP     issue #15 dependency on #12 -> backlog.json B-SHARE depends_on B-CSV
KEEP    exact original CHANGELOG.md at the reviewed archive reference
MAP     CHANGELOG.md 0.1.0 entry -> changelog.json C-TEXT -> releases.json V-OLD
MAP     CHANGELOG.md Unreleased entry -> changelog.json C-CSV
STAGE   ../finch-inspection/CHANGELOG.md with one generated entry per source entry
STAGE   other generated views beside it
PLAN    sha256:<full digest printed by the command>
PENDING old authority disposition and Git verification
```

The resulting generated body for this fixture contains:

```markdown
## Unreleased

### Added

- Add CSV export for reading lists

## 0.1.0

- Add plain-text export
```

Preview shows the original changelog reference, entry counts, source and
destination IDs, release associations and preserved narrative. The maintainer
inspects the candidate files in the separate directory before approving their
installation into the live checkout. During inspection, edits still go to
the live `CHANGELOG.md` and other existing authorities. If a published entry
is missing, duplicated or lacks a verified release association, adoption
stays pending. An edit to the live changelog during inspection makes the
reviewed plan stale. Refresh the archive and inventory from the edited
original and review the new candidate before retrying. A changed issue
observation likewise requires a new plan.

The maintainer confirms the verified candidate and applies the exact plan
with `init --apply … --expect-sha256 …`. Local changelog authority switches
when the transaction verifies all installed bytes and finalizes. The archived
original becomes historical, `changelog.json` owns the entries and the live
`CHANGELOG.md` renders them. Before finalization the transaction's starting
snapshot records the old authority. A successful rollback restores the
old live changelog and leaves cutover pending.

The maintainer uses the project's authorized procedure to mark transferred
issue fields historical and point to their new owner. For a local plan or
milestone, the governing heading can carry a dated supersession note with
the fact names and destination IDs. The governing source for each of those
facts remains active until its disposition is verified. Overall adoption
remains pending while any other authority transfer is unresolved.

Projects can keep using GitHub Issues for intake, discussion, and evidence.
Record issue origins and pinned observations in the sidecars and display their
links in the generated Markdown. The required lite layout applies to projects
with and without issues. Each transferred management fact has one active owner.
If issue #12 still decides priority, the adoption record stays `PENDING
competing authority: #12 priority` even when the local `records check` passes.
An unreadable issue or ambiguous source has the same pending outcome. Commit
the resulting layout and verify it in a clean checkout. The reviewer records
the reviewed map digest, exact installed tree, source revisions, observed
dispositions and remaining exceptions in the existing adoption record. For
the changelog, record the durable archive reference, its byte digest and the
verified installed tree. The archived entry ranges remain in the sidecars.
A source that never governed a fact may remain a historical reference.

### Preview and apply contract

- `init` requires `--project` and either preview arguments or the apply pair.
  Preview requires `--plan` and, on first creation, `--namespace`. All six
  seed files must be provided together if seeded. Its seed directory contains
  exactly the six named sidecars. Transfer input is required when an existing
  planning authority governs any fact or an existing unmarked changelog
  needs migration. The adopter inventories those authorities and supplies
  the mapping. The tool cannot discover every planning practice.
- Brownfield changelog preview requires `--inspect-dir` at a new path outside
  the live checkout and transaction storage. The installed command validates
  and materializes the twelve candidate files there for review. The plan
  includes the same exact bytes and candidate digests, and the inspection
  report identifies its plan digest. Apply uses the approved plan bytes.
  Revise the seed or original source and preview again to change the candidate.
- The transfer file contains `format: gzlite-records-transfer/v1`,
  `mappings` and `changelog` (null if no changelog migration is needed).
  Each entry in `mappings` has `source` (SourceRef), `source_fields` (nonempty
  named fact list), `destination` (RecordRef), `destination_fields` (nonempty
  list of JSON Pointers relative to the resolved record), and `disposition`
  (text describing where and how the reviewer will verify retirement). Supply
  separate entries for independently retired groups. Reject duplicate source
  facts or destination fields, unresolved destinations, and conflicting
  assignments. Include all migrated fact groups, including release membership.
- A non-null `changelog` has `source`, `archive`, `insert_at`, `entries`,
  `headings` and `retained`. `source` refers to the live `CHANGELOG.md` and
  its exact byte digest, which detects edits before cutover. `archive` is
  an available SourceRef that retrieves those same bytes from an immutable
  Git revision retained by the project or a digest-pinned archive retained
  by an existing project authority. It must be retrievable in a clean
  checkout with the project's normal access. If the tracked blob differs
  from the working file, supply an exact-byte archive before preview.
  Verify both sources and byte equality on preview and again under the writer
  guard on apply. The archive survives plan and recovery cleanup.
- `entries` lists every published and unreleased source entry. Each row
  has an `entry` SourceRef (same locator and revision as `archive`, with
  `record_id` identifying its half-open UTF-8 byte range as
  `bytes:<start>-<end>`), a `destination` changelog RecordRef and a
  `release` RecordRef or null for Unreleased. The seed entry's `origin`
  must equal `entry`. Imported release records use that same archive locator
  and revision for `history.source`, with the original release section's
  byte range. `headings` lists the exact
  byte ranges of structural headings replaced by the generated view.
  `retained` lists the narrative and whitespace byte ranges kept verbatim.
  Each retained range records its original scope as general, Unreleased
  or a published release reference. Release-specific and Unreleased
  narrative also identifies a retained heading or link that gives the
  prose that context in the candidate. The validator checks that the
  context range survives verbatim and belongs to the same scope.
  Together the three lists cover the entire source exactly once, with
  non-overlapping ranges at UTF-8 line boundaries. `insert_at` selects a
  reviewed range boundary for the opening marker. The source text
  and rendered candidate are shown together so the reviewer can confirm
  that the retained ranges contain no entries or headings that belong in
  the generated view. Review also confirms original wording, publication,
  release associations and narrative context. The validator checks each
  mapping against the seed record and
  its original entry bytes, and rejects duplicate destinations or source
  ranges, unresolved releases and inconsistent source identities.
  An incomplete inventory, ambiguous entry boundaries or a release
  association the reviewer cannot substantiate leaves adoption pending.
  The reviewer confirms that retained prose still has its original meaning
  beside the new view. For example, removing a `## 0.1.0` heading cannot
  leave an adjacent compatibility note with no visible release label.
  When the original needs a durable heading or link, the maintainer adds
  it to the live Markdown through ordinary review before previewing again.
  Preview preserves that edited original in the new archive and leaves the
  narrative bytes in place. Missing or ambiguous narrative context blocks
  cutover.
- A revision used to freeze a mutable local source is the SHA-256 of its
  exact bytes at a project-relative path. A Git snapshot uses a full commit
  and a path in that tree. A mutable GitHub issue uses a read-only `gh`
  observation by repository and issue number with node ID, number, URL, title,
  body, open/closed state and reason, update time, labels, milestone, project
  membership, parent, children and incoming and outgoing dependencies. Require
  these observations even when empty. Exhaust pagination and distinguish
  explicit null or empty from an error, inaccessible field or missing page.
  Include milestone identity, title, description, state, due date and observed
  membership when a milestone governs scope. A board or embedded workflow
  with governing custom fields needs its own verifiable snapshot and reviewed
  correspondence. An unreadable governing field leaves transfer pending.
  Preserve the full observation and relationship IDs in the plan, using sorted
  JSON object keys and stable identity order for unordered collections before
  hashing. Apply observes the same projection and hashes it again.
  A v1 source can be a project file, a Git snapshot or a GitHub issue observation.
  An external authority outside those inputs stays
  pending until the project can supply a verifiable supported source and
  prove its correspondence to the original.
- `init` consumes only the reviewed changelog entry and heading ranges and
  inserts one generated view at the reviewed boundary. Every other byte is
  retained in source order. The adopter reviews the placement and retained
  release context of narrative in the candidate diff before cutover.
  For other views without markers, append LF-separated generated content
  at EOF. Existing valid views follow the render rules. Refuse a partial
  sidecar set, different existing sidecar bytes from the proposed seed, or
  pre-existing edits inside a marked region. Reconcile existing sidecars
  through ordinary review, followed by render.
- Init preview produces a plan at an explicit path outside
  the managed paths and recovery storage. Open it exclusively. The v1 plan
  records format `gzlite-records-plan/v1`, operation, resolved checkout
  root, profile byte hash, namespace, transfer map and recheckable source
  observations, plus starting and candidate path identities and exact bytes
  for all twelve paths. Use base64 for file bytes and null for absence; the
  SHA-256 identifies the exact UTF-8 plan bytes. Provide a human-readable
  preview of the plan and resulting file diff. Preview has no authority to
  perform the apply. The adopter supplies the reviewed digest on apply.
- Init apply checks plan format, digest, operation, checkout and profile, then
  validates all embedded destinations and regenerates expected candidate
  views from the reviewed bytes. It checks unchanged inputs and source
  observations under the writer guard before preparing a transaction.
  A changed live changelog or unavailable or changed archive fails before
  writes. Pending transactions block record checks and ordinary writes
  until recovery.
  A fully installed candidate can return `NO CHANGES` if the sources still
  match. Other mismatches are stale input errors. If old authorities were
  deliberately retired after successful apply, use a new init preview or
  check, since the earlier migration plan identifies their former revisions.
  A remote authority can change after the last observation. The reviewer
  checks current dispositions again before claiming adoption acceptance.
- `check` reports local structure, consistency and generated view state.
  With `--require-tracked`, also require the twelve entries to be ordinary
  tracked files with identical stage-zero index and HEAD blob identities.
  Compare worktree content to these blobs with Git's configured path-aware
  clean conversion, and run byte-sensitive records checks on the actual
  worktree. This accepts a clean CRLF checkout.
  Apply and check keep human authority transfer separate. Check never
  establishes acceptance of a referenced release, approval or evaluation by
  finding a locator or digest alone. Arbitrary project evaluation and approval
  formats require human review. The local report distinguishes valid records
  and verified source identity from pending semantic acceptance. For
  imported records, resolve the retained archive and byte ranges directly
  from the sidecars. Report an unavailable archive or invalid range as a
  provenance failure, including after plan removal and from a clean checkout.
  Verify historical release eligibility against the committed cutover
  snapshot described below.

## Walkthrough 3 — Work with the records

In Paper Finch, the maintainer edits `work.json` once the export rows are
written. They set `T-ROWS` to `done` and change continuation to “Verify
CSV output on a clean checkout.” `records check` reports
`STALE VIEW WORK.md`. They run:

```text
$ uv run --locked gzlite records render --project .
UPDATE  WORK.md generated region
$ uv run --locked gzlite records render --project . --apply
APPLIED 1 path
```

Preview is optional and writes no managed files. Apply acquires the writer
guard, reads the current files, and validates and renders the complete
candidate before any replacements. It requires no saved preview or pasted
digest. If the files changed since an optional preview, apply uses the current
inputs under the same checks. A current view reports `NO CHANGES`.

The generated task now shows `[done]` and the new continuation. “Pair on the
first export fixture” stays byte-for-byte. The backlog still says `active`
and the release verdict is still `UNKNOWN`. The maintainer records those
distinct decisions when the applicable evidence exists.

For the changelog, the maintainer edits future entries in `changelog.json`.
When 0.2.0 publication is observed, record it in `releases.json` and set
`C-CSV`'s release reference to `V-NEXT` in the same candidate. Render keeps
the entry ID and moves its visible occurrence from Unreleased to 0.2.0.
The 0.1.0 entry remains in its original release group.

If someone types “[done]” inside the generated region by hand, render reports
`EDITED GENERATED REGION WORK.md` and changes no files. The
maintainer preserves any intended change in the sidecar or narrative, restores
the previous intact region from Git by hand and previews again.

For a recovery exercise, the maintainer edits both the priority in
`backlog.json` and the continuation in `work.json`. A single render apply
is interrupted after replacing `BACKLOG.md` but before replacing `WORK.md`.
Absent other edits, `records recover --project .` previews a rollback.
With `--apply --expect-sha256 <reported-digest>`, it restores the prior
`BACKLOG.md` bytes. Both deliberate sidecar edits stay on disk, and a fresh
render can apply the pair. If the maintainer independently edits narrative
in `WORK.md` before recovery, recovery reports
`RECOVERY CONFLICT WORK.md differs from start and candidate` and makes no
managed writes. The maintainer can save the independent narrative in a
separate file, restore the exact known starting `WORK.md`, run rollback, then
reapply their narrative and preview again. Starter never discards the edit.

## v1 sidecar schemas

The six sidecars live beneath `.gzlite/records/` as specified by the
ADR. Each sidecar holds the structured records for its Markdown document.
For example, `changelog.json` owns the change entries, `releases.json` owns
release facts and `CHANGELOG.md` owns narrative around the generated view.
Git history preserves earlier committed states.

Use strict UTF-8 JSON. In each, the exact envelope is `format` (literal
`gzlite-records/v1`), `artifact` (the filename stem), `namespace` (a
project-owned lowercase slug matching `[a-z][a-z0-9-]{0,63}`), and `records`
(an array of the artifact's one record type). Unknown keys, duplicate JSON
keys, malformed UTF-8, wrong types and unknown versions fail validation.
Fields in the tables are required, including empty arrays and explicit nulls.
Strings described as text are nonblank and contain no control characters.
IDs match `[A-Z][A-Z0-9-]{0,63}`. Record IDs are unique across all six files.
Criterion, task and gate IDs are unique within their parent and may be reused
in another parent. Choose stable IDs independently of status, release or
parent. Keep existing IDs on edits and transferred records. Use terminal
states or deferrals to retain referenced history.

`RecordRef` has exactly `namespace` and `id` and resolves within the same
namespace. `SourceRef` has exactly `locator` (text), `revision` (null or
`git-commit:<full oid>`, `git-blob:<full oid>` or `sha256:<64 lowercase hex>`),
`record_id` (text or null) and `availability` (`available`, `unavailable`
or `redacted`). Git OIDs are lowercase 40 or 64 hex characters according to
the source repository. Use project-relative paths or absolute HTTPS
locators, with `record_id` for a section, issue node or named result as needed.
An available reference requires a revision. Validate source identity and
readable contents where an authority or acceptance claim depends on it.
Unavailable or redacted sources can document gaps. Report an unresolved
claim as pending and identify the source. Evidence that cannot be evaluated
never supports a pass. Imported and cited evidence retains its owning locator.

| File and literal `type` | Exact record fields beyond `id` and `type` |
| --- | --- |
| `requirements.json` / `requirement` | `title` and `statement` text, `authority` SourceRef, `approvals` SourceRef array, `constraints` text array, `criteria` nonempty array of `{id, statement}` |
| `backlog.json` / `work-item` | `title` and `objective` text, `kind` one of `capability`, `outcome`, `gate`, `external-boundary`, `in_scope` nonempty text array, `out_of_scope` text array, `criteria` nonempty array of `{id, statement}`, `coverage` array described below, `parent` backlog ref or null, `depends_on` backlog ref array, `priority` one of `low`, `normal`, `high`, `urgent`, `state` enum below, `lifecycle_evidence` SourceRef array, `block` null or `{reason, resume_state}`, `closure_reason` text or null, `origins` SourceRef array |
| `roadmap.json` / `milestone` | `title` and `capability` text, `outcomes` outcome ref array, `forecast` release ref or null, `deferrals` array of `{scope, reason, revisit}` with all three text |
| `work.json` / `execution` | `outcome` outcome ref, `plan` and `approval` SourceRefs, `tasks` nonempty array of `{id, statement, state}` with state `pending`, `in-progress`, `blocked` or `done`, `blockers` array of `{task_id, reason, resume}` with task ID and two text fields, `evidence` SourceRef array, `continuation` text or null |
| `releases.json` / `release` | `version` text, `baseline` earlier published release ref or null, `state` one of `selected`, `published`, `withdrawn`, `impact` one of `patch`, `minor`, `major` or null, `rationale` text or null, `members` outcome ref array, `gates` array described below, `publication` null or `{approval, tag, channels}` where approval and tag are SourceRefs and channels is a nonempty SourceRef array, `history` null or `{source, publication, position}` with available SourceRefs for the original release section and observed publication, and a positive integer source position |
| `changelog.json` / `change-entry` | `category` one of `added`, `changed`, `deprecated`, `removed`, `fixed`, `security`, `other`, `summary` described below, `release` published release ref or null, `position` positive integer, `work` backlog ref array, `evidence` SourceRef array, `origin` available SourceRef or null |

Statements, reasons, resume conditions and scopes in nested objects are text.
Arrays of references and scope strings reject duplicate entries. Preserve
ordered checklist and scope prose. The remaining value rules are:

- A coverage row is exactly `{requirement, criterion_id, contribution,
  integration_owner}`. The reference and criterion ID resolve together,
  contribution is text, and integration owner is an outcome ref or null for
  a sole contribution. For several contributors to the same requirement
  criterion, all rows must name the same integration owner. One row per
  criterion per work item. Coverage records scope and never asserts
  satisfaction.
- Backlog lifecycle states are `backlog`, `designing`, `ready`, `active`,
  `blocked`, `review`, `completed` and `not-planned`. Require a concrete
  block only in `blocked`, with a resume state among the other open states.
  Require a closure reason only in terminal states. Require lifecycle evidence
  for ready, active, review and terminal states. Review prior and next
  snapshots for the eligibility and transition evidence described by the
  [paired design inputs](../../handoffs/2026-11-14-opinionated-cli-design-discussion.md#simultaneous-design-checkpoint).
  A local snapshot checker does not reconstruct transition history. Reject
  parent cycles, dependency cycles, self-links and wrong reference types.
- One execution record per outcome. Blocked tasks each have at least one
  entry in `blockers`. Other tasks have none. Plans and approvals are pinned.
  Execution blockers describe the selected task, while backlog blockers
  describe the outcome. A task update confers no outcome transition.
- Each release gate is exactly `{id, statement, verdict, inputs, evaluation}`.
  Verdict is `SATISFIED`, `UNSATISFIED` or `UNKNOWN`. Inputs are a SourceRef
  array. A resolved verdict requires nonempty exact inputs and an available
  evaluation SourceRef. The evaluation retains the immutable results and
  definitions used. `UNKNOWN` has a null evaluation and may list known inputs.
  Changed applicable inputs require a fresh evaluation before acceptance.
  The reviewer compares the asserted verdict to its actual evaluation and
  records the disposition through the project's acceptance procedure. The
  CLI validates readable source identity and references. A missing, changed
  or unreadable source leaves the dependent claim pending.
- Release versions are unique and at most one is selected. Publishing
  requires observed publication, approval and tag references, plus all
  gates satisfied against the delivered inputs. For ordinary release records,
  require a stable SemVer core, nonempty members and gates, an impact and
  rationale, and an earlier published baseline or verified first-release scope.
  Other states use null publication. An outcome may appear in only one
  selected or published scope. Keep published versions, membership and
  observed tag immutable.
  The project reviewer verifies the baseline, SemVer derivation, release
  decisions, publication evidence and history through existing policy.
  Roadmap forecasts may point to a selected or historical published
  release and carry no membership authority.
- A release with non-null `history` records publication observed before
  adoption. It has state `published` and null `publication`. Its pinned
  publication evidence must establish the version independently of the
  new sidecar. Preserve existing version labels, including historical
  prereleases or non-SemVer labels, and require unique historical positions.
  Preserve known baseline, impact, rationale, membership and gates where
  supported. Use null or empty collections for unavailable facts. A historical
  release can supply a baseline when it meets the project's version policy.
  These records never attest that current gates ran or prove
  acceptance of a new release. An unresolved historical publication leaves
  adoption pending for its entries.
- The first commit introducing the complete tracked lite records layout on
  the project's governing branch is the cutover snapshot. The adopter
  commits the exact verified candidate together and records the full
  cutover commit in its existing adoption record. Initial preview and
  apply validate historical releases using the reviewed transfer plan
  before this commit exists. Clean-checkout acceptance requires the commit.
- After cutover, `check` and `render` locate the introduction of
  `releases.json` on the first-parent history of the checked-out governing
  branch and verify the complete layout existed at that commit. They
  compare current historical release IDs, version labels and exact
  `history` objects to that snapshot. A record added later, or an ordinary
  release given a `history` object later, fails even if it references
  genuine publication evidence. Report missing or inconclusive ancestry
  as pending for historical verification, including when a shallow clone
  cannot establish the first introduction. A working-tree change to a
  sidecar cannot change the cutover snapshot.
- A new changelog entry has a nonblank text summary and null `origin`.
  An imported entry uses the exact original Markdown entry block as its
  summary, with line endings normalized to LF and the final line terminator
  represented by the renderer. Its available `origin` identifies the durable
  archive revision and exact entry range. That reference remains the provenance
  for an imported Unreleased entry if the entry is edited after cutover.
  Map a known category when supported
  by the source and use `other` for unclassified history. An empty work or
  evidence array records that no such reference was established. A null
  release renders under Unreleased. A release reference resolves only to a
  published release. Positions are unique within each release and within
  Unreleased. Reject duplicate origin ranges, retain entry IDs across edits
  and release assignment, and preserve a published entry's recorded wording
  and release association.

### Issue Artifacts as issue-level views

A GitHub issue relates to specific records through their observed issue
identity and explicit references. In the Paper Finch fixture, issue #12
relates to backlog record `B-CSV`. That record links to the relevant
requirement criterion, and the work and release sidecars refer to it where
applicable. The issue has no need for a copy of the entire backlog.

For adopters who use GitHub Issues, the preferred presentation to qualify is
a named [GitHub Issue Artifact](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/using-artifacts-with-issues)
for the issue's related records. It can show a short human-readable view,
record IDs and commit-pinned links to the source sidecars. The sidecars remain
the editable source for their structured facts. The artifact's version
records what was shown at a given source revision. A downloadable JSON
attachment is useful when a consumer specifically needs a portable snapshot
of an individual record.

Issue Artifacts are optional presentation work outside the proposed first
delivery. If separately selected, qualify the workflow with an invented
issue and committed fixture records. Verify creation, updates and retrieval
of an earlier version, with each version pointing to the correct source
records. Record the GitHub feature and CLI or API revision used.

### SP-BP alignment

The lite configuration guarantees a common local record layout and requires
the data needed to preserve SP-BP semantics. Qualify that alignment for the
selected SP-BP revision under
[ADR-0001](../../decisions/ADR-0001-001-qualify-exact-component-combinations.md).
Record the exact contract source and the disposition of each correspondence:

| Lite record | SP-BP meaning to preserve |
| --- | --- |
| Requirement | Stable statement and criterion keys, governing source revision and approvals |
| Backlog | Native issue identity when observed, kind, bounded scope, lifecycle, hierarchy, dependencies, priority and coverage |
| Roadmap | Capability and outcome grouping, forecasts and explicit deferrals |
| Work | Selected outcome, pinned plan and approval, progress, blockers, evidence and continuation |
| Release | Published baseline, selected membership, exact-input acceptance and publication evidence |
| Changelog | Stable change identity and release association, with typed references to work or evidence where applicable |

Verify the correspondence against Paper Finch's populated records and its
GitHub issue transfer case. A field may map to a native issue field or to a
linked governing document, according to the selected SP-BP contract. Record
any missing or ambiguous mapping and keep alignment pending until resolved.
Backplane owns its mode and native issue contract. The first release tests
the required local shape and verifies the correspondence. The actual
lite-to-heavy transfer and native workflow qualification keep their separate
roadmap gates. Future schema revisions require explicit migration and fixture
verification. v1 refuses newer formats.

## Generated view and recovery details

A view uses the two full-line v1 markers shown in the walkthrough. A marker
with the reserved opening or closing prefix and malformed syntax, an unknown
version, a wrong artifact, extra markers or a mismatched pair is a conflict.
The opening marker stores SHA-256 of the body bytes between the marker lines.
Verify it before comparing to the newly generated body. A matching old hash
and different deterministic output means stale. A mismatched hash means an
edited region. The digest detects accidental edits, with Git and reviewer
inspection as the provenance for a disputed prior view.

Generate UTF-8 with LF inside the replacement region. For the five
management views other than the changelog, use the field order above and
record ordering by ID. In each section render the ID, title
or outcome, and each nonempty structured field in schema order. Render
RecordRefs with their IDs, and sources as escaped locators with revisions and
availability. Sort set-like reference arrays by identity, preserve checklist
order, and escape Markdown and raw HTML in user strings. Empty arrays render
as `No records yet.` when the entire artifact is empty. Own the opening line
through the closing line's terminator and preserve all bytes outside that
span, including surrounding CRLF and a trailing narrative without a newline.
Accept LF or CRLF in a previously intact region. If Git converted body line
endings, compare the stored digest to its LF-normalized body and compare
content in LF. A current CRLF view needs no rewrite. The managed Markdown
files must be UTF-8.

Generate the changelog inside one marked region. Render Unreleased first,
post-adoption releases in descending numerical SemVer order and imported
release groups in source order using their recorded positions. Resolve
release versions and publication states from `releases.json`. Within each
historical release, render entries in source order using their positions. For
Unreleased and subsequent releases, group entries in the schema's category
order and use position within each category. Render imported entry blocks
with their retained Markdown and new summaries as escaped Markdown list
items. Omit empty category and release groups. Retain the Unreleased heading
when there are no unreleased entries. On brownfield initialization, verify
the exact original independently of the generated region and preserve every
unmapped byte described in the reviewed transfer inventory.

Use a single nonblocking OS-backed advisory lock across init apply, render
apply and recovery apply. Locate the stable lock file and transaction under
the checkout's private Git admin directory using Git's worktree-specific
path resolution. Keep the lock inode in place and hold its descriptor until
work completes. A process exit releases the OS lock. A concurrent writer
reports busy. Use the same guard for reading a consistent preview or check
and report a pending transaction before trusting its managed paths. Refuse
linked or unexpected paths, reparse points, multiply linked files and
nonregular destinations, including unsafe ancestors. Compare paths under the
real checkout and validate the canonical allowlist on each write. Treat the
Git admin directory resolved by Git as the private root for scratch state.

During apply, validate all twelve candidate inputs and treat only changed
paths as write participants. The durable manifest contains format
`gzlite-records-transaction/v1`, operation, checkout identity, the reviewed
plan digest for init or the validated candidate digest for render, fixed
canonical path order, starting and candidate identities
(length and SHA-256 or absent), exact snapshots, and directories the
transaction may need to create. Record unchanged managed inputs and profile
identity as read preconditions. For a changelog cutover, also record the
archive reference and byte digest as a read precondition. Record the exact
reserved scratch path for each replacement, chosen absent before manifest
activation. Include a
manifest digest and validate the snapshot hashes before use. Make the
complete manifest and snapshots durable
in a temporary private directory, then atomically activate that directory
before making managed changes. An incomplete preparation cannot have made
managed writes. Preserve existing permission bits where supported and create
new files with ordinary checkout permissions.

Immediately before replacing each destination, recheck its expected bytes and
safe path. Stage replacement bytes on the destination filesystem, flush them
and replace with the platform's atomic single-file operation. Flush directory
updates where the platform provides it. Verify the complete result before
finalizing. Finalization atomically renames the active transaction out of
the recovery slot before deleting its private snapshots. Clean up incomplete
preparations and finalized private directories under the guard. Preserve an
unexpected filesystem entry for inspection. Same-directory scratch files use
exclusive creation at the reserved paths, stay untracked, and can be visible
after interruption. Do not change Git ignore configuration. On recovery,
clean expected regular scratch files whose bytes are an exact prefix of the
staged starting or candidate snapshot for that destination. Stop on
unexpected bytes or path types. Directory creation is idempotent.
Rollback removes an introduced directory
only if it is verified empty, otherwise it preserves its contents.

Recovery preview classifies every participant and binds its report to the
manifest digest and observed state digest. Recovery apply rechecks both under
the guard. Validate unchanged managed inputs and the profile as well as the
write participants before classifying the outcome. If an unchanged input has
drifted, report it as a conflict and retain the transaction for inspection.
For all-candidate finalization verify the complete local candidate and the
retained archive against the manifest. If the archive is unavailable or
differs, keep the transaction pending and report the failed precondition.
Mixed-state rollback uses the starting snapshots to restore the prior
changelog. Old external authorities remain subject to review before
adoption acceptance. All participants must match a recorded state before
any managed write. Recheck the path's identity immediately before changing it.

| Observed participant bytes | Recovery action |
| --- | --- |
| All starting | Finalize the abandoned transaction. Restore absence by removing empty transaction-created directories when safe. |
| All candidate | Verify the candidate and its archive precondition when applicable, then finalize. |
| Mixed, all recognized | Roll back in reverse write order to the starting bytes, removing a file only when it was originally absent and still has candidate bytes. Verify all starting states, then finalize. |
| Any independent edit, unsafe entry or corrupt manifest | Report the path or corrupt state and stop with the manifest and snapshots available. |

An interruption during rollback leaves a mixture with the same two identities,
so recovery can run again. If an independent edit arrives during rollback,
the affected path fails its next comparison and the transaction stays active.
Verify recognized bytes after each replacement and across the whole set before
finalization. The guard coordinates starter writers in one checkout. Editors,
Git and remote services do not participate in that lock. Run with the records
closed to other writers during apply and recovery. Qualify process
interruption on both supported operating systems. Power-loss durability
depends on filesystem and platform flush semantics and has no v1 acceptance
claim. A noncooperating overwrite in the interval
between a comparison and atomic replacement cannot be prevented by a portable
filesystem compare-and-swap. Git supplies the coherent committed snapshot.

Successful preview, check or apply returns zero. Validation conflicts, stale
plans, unsafe paths and pending recovery return nonzero and name the failed
precondition. A valid preview can report pending future actions. Report
existing recognized pending states, such as missing selection or an incomplete
layout, with a nonzero check result. A plan file is review material and may
contain private project text. Keep it local and remove it after acceptance.

## Acceptance of the first delivery

Exercise the installed commands from a fresh lite project and a brownfield
fixture on macOS and Windows. Verify a clean checkout has the twelve tracked
paths. Include both empty and populated initialization, reproducible
rendering, direct render apply without a saved preview, unchanged-content
repeats, invalid schemas and references,
source invalidation, unresolved competing authority, edited generated sections,
narrative preservation and independent adopters using their existing gates.
Verify the SP-BP correspondence against the recorded contract revision,
including both local-only facts and facts with GitHub issue origins.

For brownfield changelogs, exercise several published release groups,
a legacy version label, multiline entries and links, retained narrative,
and existing unreleased entries. Verify preview leaves the live changelog
byte-identical. Edit that live file during inspection and verify apply of
the stale plan writes zero managed paths. Refresh the archive and apply a
newly reviewed candidate. Confirm that authority switches only on verified
finalization and rollback restores the old changelog. From a clean checkout
after discarding the inspection tree and plan, retrieve the exact prior
file and each imported entry range through the sidecar references. Verify
that an unavailable archive blocks all-candidate recovery finalization
and fails provenance checks after cutover. Compare the reviewed source
inventory, JSON records and generated Markdown one to one. Assert
preserved entry wording and release grouping, one occurrence
per entry, preserved narrative bytes and reproducible order. Include a
compatibility note between two releases. Verify cutover stays pending
when regeneration would detach its heading. Add an explicit retained
release label through review, preview again, and verify the candidate
keeps both the note bytes and its release context. Verify a
historical release with verified publication and unavailable old acceptance
facts can be imported. Verify the same historical evidence cannot satisfy
a new release's gates. On a later commit, try adding a new historical
release and changing an ordinary release to use `history`. Both must fail,
including when their publication evidence resolves. Verify a clean full
checkout can resolve the cutover snapshot and an incomplete history cannot
pass historical verification. Reject missing and duplicate mappings, invented
entries, ambiguous release associations, unavailable publication, stale
source bytes, mismatched archive bytes and references to unpublished
releases. Verify the Unreleased-to-published transition keeps the entry ID
and produces one rendered occurrence.

Reach faults before manifest activation, between file replacements, during
rollback and after the final replacement. Exercise all four recovery outcomes,
a second writer and unsafe paths. Assert file bytes and transaction state.
Include interruption between writes to `CHANGELOG.md` and `changelog.json`
during initialization, and an independent changelog edit before recovery.
Keep the existing four routine hooks and check the actual installed command.
Keep the existing adopter verifier and host setup working through their
normal entry points. The release candidate needs input-matched integration
and hosted qualification, observed old-authority disposition in the
brownfield fixture, and released-source evidence to close the roadmap item.
