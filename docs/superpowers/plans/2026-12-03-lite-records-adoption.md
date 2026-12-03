# Lite records implementation plan

> **For implementers** — Follow the Superpowers execution workflow selected
> for this plan. Run each task's negative control before implementation and
> verify the public behavior before committing on `main`.

**Goal** Ship an installed `gzlite records` workflow that lets lite adopters
create, adopt, render, check and recover their twelve management files.

**Architecture** The six JSON sidecars own structured facts. Six root Markdown
files expose deterministic views and retain surrounding narrative. Brownfield
cutover uses a reviewed byte-bound candidate, a durable archive and recoverable
local writes. External authority dispositions use the adopter's existing
review process.

**Tools** Managed CPython 3.14.10 and locked uv. Use unittest, Git, the
standard library and the existing read-only `gh` interface for GitHub sources.

**Design and approval** The maintainer answered “yes” to approval of the revised
[feature design](../specs/2026-11-22-lite-records-adoption-design.md) as written
on December 3, 2026. This is an agent transcript of that exchange. The
reviewed design SHA-256 is
`fecd0615e06aa2b8fdc86471a64802a58e8da2c00c826cad57ce673eb1825f66`.
[ADR-0005 edition 3](../../decisions/ADR-0005-003-own-lite-management-records-in-the-starter.md)
governs ownership, layout, cutover and recovery.

**Version decision** Published baseline **0.18.2** at
`d0445f7a41153415d01c5f0b803117c3b1261546`. This compatible feature would
advance to **0.19.0** if selected as the next release. The approval covers
the design and planning. Selection and release commit version mirrors
follow the [versioning procedure](../../versioning.md#required-version-decision-procedure).
[Governing scope](../../../ROADMAP.md#lite-management-records-and-follow-through)

## Constraints

- Require explicit lite selection. Respect missing, heavy, malformed and
  conflicting project authority. Keep normal configure, freshen, verifier,
  profile and native activation behavior.
- Manage exactly the six approved Markdown paths and six `.gzlite/records/*.json`
  paths. Preserve unrelated bytes and files. Keep scratch and recovery state
  local and untracked. Use invented projects and data.
- Keep GitHub on the source observation side. Issue Artifact qualification,
  typed commit records and lite-to-heavy transfer have separate scope.
- Exercise installed macOS and Windows behavior per the design, plus the
  publisher's existing hosted Linux gate. Verify Backplane correspondence
  at the exact selected revision with Backplane disabled during local tests.
- Use normal hooks for commits. Run focused suites for each task and the
  full starter checkout and installed-artifact gates at integration.

## Review focus

- Unsafe or linked path components and unsupported profiles fail before reads or writes (Task 1).
- A dirty generated region or a CRLF checkout preserves surrounding bytes (Task 2).
- A stale original, lost release heading or mismatched archive prevents brownfield cutover (Task 3).
- A later release cannot acquire historical status, and a shallow clone reports pending when it cannot prove the cutover (Task 4).
- Simultaneous writers and interruptions before and after final replacement leave a recoverable, verified state (Task 5).

For new seams, use minimal importable scaffolding in the working tree so the
negative control reaches a behavior assertion. An import error, missing
command or generic bootstrap failure does not establish that control. For a
fault case, require the expected diagnostic or independently observed fault
and assert the relevant before-and-after bytes.

## Task 1 — Files, profile and strict snapshot validation

**Files** Create `src/gzlite/records/__init__.py`, `src/gzlite/records/schema.py`,
`src/gzlite/records/project.py` and
`tests/test_records_schema.py`. Keep canonical paths and the schema in this
package. Reuse `STATE_DIRECTORY`, `is_link`, `space_free` and the profile
settings validator used by `cli.profile_check`. Check the actual lite value
at the records entry point.

**Interfaces** `schema.parse_sidecars(files: Mapping[Path, bytes]) -> Snapshot`
validates the six canonical envelopes, per-artifact records and references.
`project.open_project(root: Path) -> RecordsProject` validates the checkout,
explicit profile and path safety. `RecordsProject.read_files() -> dict[Path, bytes | None]`
returns one entry per managed path and null for absence.

- [ ] Add `test_valid_empty_and_populated_snapshots`,
  `test_invalid_schema_and_reference_leave_project_untouched`, and
  `test_records_requires_explicit_lite_and_safe_paths`. Assert twelve unique
  paths, six artifacts, no wrong namespace or unresolved reference, and
  refusal of duplicate keys, closure or lifecycle mismatches, cycles,
  missing lite selection and unsafe entries. Exercise Windows reparse points
  where supported and hard links where supported.
- [ ] Run `uv run --locked python -m unittest discover -s tests -p test_records_schema.py -v`.
  Confirm the invalid-snapshot and unsupported-profile assertions fail when
  the scaffold accepts those inputs.
- [ ] Implement the v1 schemas, exact value sets, reference typing, history
  shape, path allowlist and profile checks from the design. Re-run the focused
  suite and commit the validation seam.

## Task 2 — Deterministic Markdown

**Files** Create `src/gzlite/records/views.py` and `tests/test_records_views.py`.

**Interfaces** `views.render_views(snapshot: Snapshot, originals: Mapping[Path, bytes | None]) -> dict[Path, bytes]`
returns six root Markdown candidates or reports the path and reason for a
conflict. `views.changelog_body(snapshot: Snapshot) -> bytes` supplies the
generated changelog body to the brownfield transfer planner.

- [ ] Add `test_changelog_renders_unreleased_and_published_groups_once`,
  `test_render_preserves_narrative_and_crlf`, and
  `test_edited_or_malformed_view_blocks_entire_candidate`. Assert stable
  output on repeat, preserved narrative, history order, category order for
  new releases, and the same entry ID appearing once after publication.
- [ ] Run `uv run --locked python -m unittest discover -s tests -p test_records_views.py -v`
  and capture the failing controls.
- [ ] Implement the exact v1 marker and digest contract, deterministic
  ordering, source and reference rendering, legacy entry block preservation
  and Markdown escaping. Re-run the suite and commit. Defer source-file
  consumption for an existing unmarked changelog to Task 3.

## Task 3 — Plan, inspect and validate authority transfer

**Files** Create `src/gzlite/records/transfer.py`, `src/gzlite/records/plans.py`
and `tests/test_records_transfer.py`.

**Interfaces** `transfer.observe_sources(project: RecordsProject, transfer: Transfer) -> SourceObservations`
captures pinned source content.
`transfer.read_pinned_source(project: RecordsProject, source: SourceRef) -> bytes`
resolves a retained source and checks the declared revision.
`transfer.migrate_changelog(transfer: Transfer, observations: SourceObservations, snapshot: Snapshot) -> bytes`
produces the initial marked changelog. `plans.build_plan(project: RecordsProject, namespace: str | None, seed: Path | None, transfer: Path | None) -> InitPlan | None`
returns no plan when the exact layout is current.
`plans.write_preview(plan: InitPlan, output: Path, inspection: Path | None) -> str`
materializes the reviewed bytes and returns their plan digest.
`plans.recheck_plan(project: RecordsProject, path: Path, expected_sha256: str) -> InitPlan`
verifies plan identity, regenerates the candidate and checks sources before
the transaction starts. The verified `InitPlan` exposes all twelve starting
and candidate byte values, the plan digest, the observed profile byte
digest and the archive reference and byte digest when applicable. These
fields feed Task 5's init adapter.

- [ ] Add `test_inspection_isolated_and_live_edit_invalidates_apply`,
  `test_changelog_requires_complete_one_to_one_inventory`,
  `test_retained_release_note_requires_visible_context` and
  `test_github_observation_rejects_incomplete_relationships`. Use two
  published releases, a multiline entry, a link, an unreleased entry and a
  note whose old release heading is removed. Assert the valid migration
  retains the note and its label, maps each entry once, recovers the exact
  archive bytes and leaves live paths byte-identical during inspection.
  Negative cases include a changed live file, wrong archive bytes, a missing
  published entry, duplicated destinations, invalid release association,
  a missing page and an unavailable governing field.
- [ ] Run `uv run --locked python -m unittest discover -s tests -p test_records_transfer.py -v`
  and confirm that the stale-input control reaches plan recheck after a
  successful preview. The test fails if the old plan is accepted or any
  live managed byte changes, even when the command exits nonzero.
- [ ] Implement the approved schemas and source projections, full byte
  partition, archive-backed origin references, retained context and
  exclusive plan and inspection output. Recheck the same pinned inputs at
  apply. Keep GitHub calls read-only. Re-run the focus suite and commit.

## Task 4 — Clean Git proof and historical eligibility

**Files** Create `src/gzlite/records/history.py` and `tests/test_records_history.py`.

**Interfaces** `history.verify_tracked(project: RecordsProject, paths: Sequence[Path]) -> None`
compares ordinary stage-zero and HEAD blobs, using Git's path-aware clean
conversion for worktree identity.
`history.verify_cutover(project: RecordsProject, snapshot: Snapshot, governing_ref: str | None) -> None`
verifies historical IDs, versions and exact history objects against the
governing ref. Validate durable source ranges through
`transfer.read_pinned_source`. Use direct Git subprocesses
with `clean_git_env` and the explicit project root.

- [ ] Resolve an explicit adopter-selected `--governing-ref` on `check` and
  `render` when supplied. Otherwise use the repository's declared
  `refs/remotes/origin/HEAD` when available. Require an exact local branch
  or remote-tracking ref and peel it to a commit once per operation.
  Do not infer authority from the checkout branch, detached HEAD or the
  names `main` and `master`. Only historical verification needs this input.
  Missing or inconclusive governing history reports pending.
- [ ] Search the resolved governing commit's first-parent history for the
  first introduction of `releases.json`. Verify all twelve ordinary files
  existed there. Require the checked-out commit to descend from that
  cutover, including for detached and topic-branch checkouts. Compare
  the current historical records with the governing snapshot. Use
  checked-out HEAD for the tracked-file cleanliness check.
- [ ] Add `test_clean_checkout_resolves_origin_after_plan_removal`,
  `test_later_history_rejected_with_valid_evidence`, and
  `test_shallow_history_cannot_verify_cutover`. Include a detached commit
  descended from cutover, a detached commit preceding it, and a divergent
  topic branch whose own import cannot become the anchor. Assert a full
  clean clone verifies exact original ranges, a later published release
  with valid evidence fails when given `history`, and absent ancestry
  reports pending. Include ordinary clean CRLF files and an unborn
  checkout without imported releases.
- [ ] Run `uv run --locked python -m unittest discover -s tests -p test_records_history.py -v`.
  Require the genuine archive and publication refs to resolve before
  asserting the later record fails specifically on historical eligibility.
- [ ] Implement tracked-file checks, first-parent cutover verification and
  provenance checks after plan cleanup. Initial transfer remains verified
  by its reviewed plan before the first commit. Re-run and commit.

## Task 5 — Guarded apply and recovery

**Files** Create `src/gzlite/records/transactions.py` and
`tests/test_records_transactions.py`. Share Task 1's allowlist and path checks.
Keep the durable record-specific transaction separate from the existing
migrate staging path.

**Interfaces** `transactions.guard(project: RecordsProject) -> AbstractContextManager[None]`
holds the per-checkout lock.
`transactions.from_init_plan(plan: InitPlan) -> ChangeSet` carries the
approved digest, exact starting and candidate bytes, observed profile
identity, and archive reference and byte digest when applicable.
`transactions.from_render(starting: Mapping[Path, bytes], candidate: Mapping[Path, bytes], profile_sha256: str) -> ChangeSet`
binds the same twelve paths and profile identity to a digest of the
validated current candidate. Render uses the existing records and their
verified provenance.
`transactions.apply(project: RecordsProject, change: ChangeSet) -> tuple[Path, ...]`
requires the guard. It computes write participants from differing paths
and records unchanged managed files and profile identity as read
preconditions. Store an init archive identity in the manifest for
all-candidate finalization. Starting snapshots support mixed-state rollback.
`transactions.inspect_recovery(project: RecordsProject) -> RecoveryReport`
classifies participants and returns the digest. `transactions.recover(project: RecordsProject, expected_sha256: str) -> RecoveryReport`
rechecks the observed state and performs the reviewed action.

- [ ] Add `test_interruption_between_changelog_writes_rolls_back`,
  `test_recovery_refuses_independent_edit_or_missing_archive` and
  `test_second_process_gets_busy`. Also verify both ChangeSet adapters
  carry all path identities, profile digest, correct operation digest and
  applicable archive data into the durable manifest. Exercise all-starting,
  all-candidate, mixed and conflict states, interruption before activation and during
  rollback, and a changed read precondition. Assert exact live bytes, private
  recovery state, and untouched interrupted edits. A missing archive blocks
  all-candidate finalization, while recognized mixed state restores starting
  bytes. Exercise actual process termination and a second process.
- [ ] Run `uv run --locked python -m unittest discover -s tests -p test_records_transactions.py -v`.
  Require the injected interruption and second writer to be observed.
  Fail the recovery control if it overwrites the independent edit, drops
  the pending manifest, or reports finalization with an unavailable archive.
- [ ] Implement the Git-admin lock, durable manifest activation, atomic
  replacements, scratch verification, rollback and finalization. Use the
  design's per-platform lock and flush contract and preserve the result on
  retry. Re-run and commit.

## Task 6 — Public CLI, adopter guidance and integration

**Files** Create `src/gzlite/records/commands.py`,
`tests/test_records_cli.py` and `tools/verify_records_installation.py`.
Modify `src/gzlite/cli.py`,
`docs/adoption-workflow.md` and `tools/verify_distribution.py`.
Update `CHANGELOG.md` and `ROADMAP.md` when implementation is verified.

**Interfaces** `commands.add_parser(subparsers) -> None` adds the public
`records init|check|render|recover` hierarchy to the existing parser.
`commands.run(args: argparse.Namespace) -> int` dispatches the spec's
argument combinations, output and exit statuses without changing other
commands. Hold the same guard from the initial consistent read through
finalization on apply. For init, recheck the plan under that guard, convert
it with `transactions.from_init_plan` and pass the result to `apply`.
For render, read and validate the complete files and provenance under the
guard, render the candidate and pass `transactions.from_render` its
starting bytes, candidate bytes and observed profile digest. Keep other
authorities pending until reviewed.

- [ ] Add `test_installed_empty_and_seeded_lite_lifecycle`,
  `test_brownfield_preview_apply_and_clean_checkout` and
  `test_cli_reports_conflict_and_recovery_without_unrelated_writes`. Assert
  the canonical command and messages, exact twelve tracked paths, no plan on
  an up-to-date retry, no writes on failed validation, direct render apply,
  preserved adoption tooling and unchanged hooks. Exercise the archive,
  incomplete transfer, grouping and recovery cases through the public seam.
- [ ] Run `uv run --locked python -m unittest discover -s tests -p test_records_cli.py -v`
  with the parser wired to the initial scaffold. A successful preview must
  reach the assertion about the twelve output paths. For stale-plan and
  recovery cases, assert the specific diagnostic and the preservation of
  live bytes, including the independently edited file.
- [ ] Wire CLI and installed verification. Document the verified handoff
  from old authority through inspection, apply, commit and clean-checkout
  proof, including how a repository supplies its governing ref for
  historical verification. Run the focused suite, then the checkout gate including locked
  all-group sync, pre-commit, `gzlite validate`, resource parity,
  `uv build --no-sources`, and `uv run --locked python tools/verify_distribution.py`.
- [ ] Implement `tools/verify_records_installation.py --wheel <path>`. Install
  the specified wheel without dependencies into an isolated uv environment,
  invoke its CLI from outside the publisher checkout, and exercise empty
  and populated init, a brownfield transfer, provenance after plan cleanup
  and recovery with a real interrupted writer. Fail on a missing assertion
  or failed case. Report the candidate commit, wheel SHA-256, actual Python
  and uv versions, platform and named scenario results.
- [ ] Commit the verified implementation with normal hooks. Run the existing
  hosted Linux publisher gate for that exact commit when Git sync is
  authorized. On macOS ARM64 and Windows x64 runners, check out the same
  SHA and run `uv sync --locked --all-groups --extra verification`,
  `uv build --wheel --no-sources`, and
  `uv run --locked python tools/verify_records_installation.py --wheel <built-wheel>`.
  Use project runner access or an authorized disposable qualification job.
  Record each runner and result against the SHA. If a runner is unavailable,
  leave the required platform acceptance pending.
- [ ] Review SP-BP correspondence at the selected source revision with
  local-only and GitHub-origin records. Record unresolved evidence and keep
  release selection and publication separate.

## Implementation checkpoint

On December 3, 2026 the maintainer approved execution on `main`. The
approved plan text before this checkpoint has SHA-256
`0e3220406c29e1b8bc4d6141de8722138e77ca472fb6855d99f9f1fac32f924c`.
The review fixes cover retention of published changelog records, source
verification before apply, stable rendering across JSON key order, and
durable issue provenance. The focused tests also observed a real interrupted
writer and rejected a concurrent process.

The pinned [Backplane modes contract](https://github.com/tvproductions/superpowers-backplane/blob/0963ecd460cce3219bbb7100bab9c068025871b6/docs/superpowers-backplane/modes.md)
retains project requirements, issue identities, dependency and lifecycle
evidence, release scope, and handoff continuity as separate authorities.
Requirements and backlog records retain pinned authority and issue origins.
Roadmap, work, releases and changelog retain the links needed for planning,
continuation and release evidence. The local and invented GitHub fixtures
exercise those references with Backplane disabled. Native Backplane transfer
and workflow qualification retain their separate scope.

Platform acceptance tracks the local macOS wheel separately from Windows
and hosted Linux results. The installed verification script takes an exact
wheel path and can be run on each authorized host. Required host evidence
remains open until observed.

The December 3 local implementation commit is
`e7e9701eeb7b3c70a45d6065689956113239e1ef`. Its normal hooks, catalog and
resource checks, and source and installed distribution checks passed.
The macOS ARM64 installed-wheel run passed all 17 records tests with managed
CPython 3.14.10 and uv 0.13.12. The wheel SHA-256 was
`b56d2584f09be83a7d59a2f4b1f8d4073a99538acdbefed69481b0be3c811001`.
On December 3 the publisher synced `823f5791e1648cb2de828ce9c5b9e550a61be5b6`.
All three hosted Linux jobs passed at that SHA. A private qualification
workflow on fixture commit `723476d1fa797dc95dc929a31baab68284d8a9ff`
verified checkout of the same publisher SHA on Windows x64 and passed
all 17 installed records tests with CPython 3.14.10 and uv 0.13.12.
Its wheel SHA-256 matched the macOS-qualified wheel above.
[Hosted Linux run](https://github.com/tvproductions/gzlite/actions/runs/47076951625) ·
[Windows x64 run](https://github.com/ahuimanu/gz-starter-bootstrap-qualification-20261121/actions/runs/47077044371)
