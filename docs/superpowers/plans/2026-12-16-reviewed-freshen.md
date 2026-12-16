# Reviewed template updates implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let a Git adopter resolve conflicts in a private candidate, apply the exact reviewed result and safely reverse a successful update.

**Architecture:** Extend the existing freshen planner with a pure fragment merge and a private review directory. Guard mutation with a checkout lock and a separate durable snapshot. Reuse host preparation, path validation and fingerprinting.

**Tech Stack:** Managed CPython 3.14.11, uv >=0.13.5, standard library, Git, unittest.

**Spec:** [Approved design](../specs/2026-12-16-reviewed-freshen-design.md) · [ADR-0018 edition 1](../../decisions/ADR-0018-001-isolate-update-review-and-recovery.md) · [0.26.0 scope](../../evidence/2026-12-16-0.26.0-release.md)

**Local execution complete.** See the [publisher results and outstanding pilot](../../evidence/2026-12-16-0.26.0-release.md#publisher-fixture-evidence-december-16). The checkboxes cover implementation and local verification only.

## Global Constraints

- Work on main. Use invented fixtures and separate temporary Git worktrees.
- Only `AGENTS-gzlite.MD` is editable. Require an exact historical base and verified full target SHA. Keep every other output fixed.
- Keep private review and recovery data separate. Never expose file contents in logs, stage them, or install plugins. Block unsupported privacy guarantees.
- Preserve existing commands outside pending recovery. Respect ADR-0011 and ADR-0016 for native state. Keep version mirrors at 0.25.0 until publication.
- Paths below use S for `src/gzlite/` and T for `tests/`. Each test step names a unittest method and its principal assertions. Use `FreshenCase` from `tests/test_freshen.py` for adopter fixtures. Run each listed command before implementation to see the intended failure and afterward for zero failures. Commit only the named files with normal hooks.

## Review Focus

1. A repeated paragraph can align to the wrong occurrence. Require a conflict on ambiguous overlap (task 1).
2. An editor can replace a proposed file with a link. Refuse it on review and apply (tasks 2 and 5).
3. Two worktrees can have identical inputs. Reject each other's review and recovery data (tasks 2 and 3).
4. A crash may occur between a rename and its progress record. Inspect actual bytes before recovery (task 4).
5. A working host may disappear during undo. Verify restoration of the updated installation or leave recovery pending (task 5).

---

### Task 1 — Merge instructions without filesystem access (R1)

**Files:** Create S`fragment_merge.py` and T`test_fragment_merge.py`.

**Interfaces:** `merge_fragment(base: bytes, local: bytes, target: bytes) -> Merge` returns immutable `Merge(content: bytes, conflicts: tuple[str, ...])`. Raise `ValueError` for invalid text.

- [x] Write `test_setting_matrix` using the approved four rows. With base blue assert green/blue yields green, blue/amber and amber/amber yield amber. For green/amber assert `len(result.conflicts) == 1` and all three values appear in the block. Assert two runs are identical.
- [x] Add `test_prose_boundaries` for disjoint edits, competing insertions, deletion versus edit and ambiguous repetition. Assert only disjoint edits merge automatically. Check missing final newline, CRLF preservation, invalid UTF-8 and mixed endings.
- [x] Run `uv run --locked python -m unittest discover -s tests -p test_fragment_merge.py` for red.
- [x] Implement base-relative line intervals with `difflib.SequenceMatcher(autojunk=False)`. Compare normalized text, preserve original local bytes where unchanged, group overlapping intervals, coalesce equal results and mark unresolved groups in base order. Refuse marker collisions.
- [x] Repeat the command for green.
- [x] Commit the merge and tests.

### Task 2 — Export and recheck a private candidate (R1)

**Files:** Create S`update_review.py`, T`test_update_review.py`. Extend S`freshen.py` at `plan_freshen` and `_Builder.finish`.

**Interfaces:** Consume task 1 and `plan_freshen(project: Path, ref: str)`. Produce `export_candidate(root: Path, ref: str, directory: Path) -> dict[str, object]` and `review_candidate(root: Path, ref: str, directory: Path, *, prepare_native: bool) -> FreshenPlan`. A blocked review has no usable fingerprint.

- [x] Write `test_export_review` asserting `self.tree() == before`, equal repeated reviews, no raw fixture values in JSON, no fingerprint with markers and a changed digest after resolving differently. Cover no-op and local-only edits.
- [x] Add `test_refuse_untrusted_candidate` for absent history, altered policy links, adapted policy, fixed host edits, missing files, extra paths, existing destination, symlink/hardlink, case alias and a copied review from another worktree. Assert refusal before writes.
- [x] Run `uv run --locked python -m unittest discover -s tests -p test_update_review.py` for red.
- [x] Use `history.release_for` on the loaded history and `migrate_legacy.release_fragment` with recorded mode. Export private `original/`, `local/`, `target/`, `proposed/` plus a versioned manifest of presence, ownership, hashes and operations. Distinguish generated outputs from files with no provable original. Block uncertain managed replacements. Reject destinations inside project or Git metadata.
- [x] Recompute the full plan on review. Compare trusted inputs against the manifest, validate membership and original policy references, reject delimiters and regenerate writes and backups using final candidate bytes. Bind format, checkout, revisions, absence, modes, operations, native intent and result digests through `fingerprint.fingerprint`. Keep raw bytes private.
- [x] Repeat the command for green and run `uv run --locked python -m unittest discover -s tests -p test_freshen.py` for compatibility.
- [x] Commit the candidate planner and tests.

### Task 3 — Protect the entire checkout write set (R2)

**Files:** Create S`update_store.py`, T`test_update_store.py`. Integrate guards in S`cli.py`, S`drift.py` and S`codex_operations.py`. Reuse S`codex_recovery.py` path and privacy checks.

**Interfaces:** `guard(root: Path, *, recovery: bool = False) -> AbstractContextManager[None]`, `begin(plan: FreshenPlan) -> Snapshot`, `load(root: Path, update_id: str) -> Snapshot`. Snapshot carries ID, checkout, phase, direction, path entries, native intent and review digest.

- [x] Write `test_snapshot_round_trip` asserting exact prior bytes and modes for tracked Codex settings, old lock, fragment, backups and deletes. Distinguish empty files from absence. Assert independent IDs and cross-worktree refusal.
- [x] Write `test_fail_closed` injecting disk exhaustion, insecure permissions, corrupt blobs and lock contention. Assert `self.tree() == before`. With pending state assert configure, localize, migrate, both freshen modes, normal undo and overlapping activation refuse writes. Allow inspection.
- [x] Run `uv run --locked python -m unittest discover -s tests -p test_update_store.py` for red.
- [x] Resolve private Git administration paths per worktree. Use a separate `gzlite-updates` directory, owner-only access, exclusive IDs and atomic durable writes. Verify all before-images, directory creation, expected after hashes and modes before writing a pending marker. Refuse overlapping Codex recovery.
- [x] Acquire one common writer guard at each outer mutation boundary before native locks. Do not reacquire inside nested calls. Preserve non-Git legacy behavior outside this mode. Ensure interrupted locks permit safe recovery without stealing a live lock.
- [x] Repeat for green and run `uv run --locked python -m unittest discover -s tests -p 'test_codex_*.py'`.
- [x] Commit storage, guards and tests.

### Task 4 — Reverse completed and interrupted changes (R2, R3)

**Files:** Create S`update_transaction.py`, T`test_update_transaction.py`. Extend S`update_store.py` and the existing write boundary in S`cli.py` to journal each operation.

**Interfaces:** Consume task 3. Produce `execute(plan: FreshenPlan, verify: Callable[[], None]) -> str` returning the update ID and `restore(root: Path, update_id: str | None, *, pending: bool, fingerprint: str | None, verify: Callable[[], None]) -> dict[str, object]`. An absent restore fingerprint previews only.

- [x] Write `test_successful_undo` asserting restored bytes and permissions, removed newly created files, retained unrelated files, surviving evidence, and refusal of older IDs, changed paths, replay or stale undo digest.
- [x] Write `test_interruption` stopping on either side of each rename during apply and undo. Assert a fresh process can recover known mixtures to the start of that operation. Assert foreign edits remain untouched. Inject failed verification and failed reversion separately.
- [x] Run `uv run --locked python -m unittest discover -s tests -p test_update_transaction.py` for red.
- [x] Under the caller's guard, journal intent and completion around each mutation including transient staging. Compare against the complete observed state immediately before writes. Snapshot updated bytes before undo. Hash undo direction, identity, operation list and current state separately. Restore in reverse order, pruning only empty owned directories.
- [x] On failure revert to the starting snapshot and verify it. Retain pending on uncertainty. Allow reviewed pending recovery only for known states. Retain completed evidence and reject repeated undo. Require an explicit owner retirement action outside apply. Never prune other updates.
- [x] Repeat for green. Commit transaction logic and tests.

### Task 5 — Connect the CLI and native verification (R1–R3)

**Files:** Modify S`cli.py`, S`freshen.py`, S`drift.py` and S`codex_native.py`. Create T`test_reviewed_freshen_cli.py`.

**Interfaces:** Wire tasks 2–4 to the five invocations in the design plus `rollback --project ROOT --pending`. Preserve the existing JSON and exit conventions. Bind `--prepare-native codex` consistently across review and apply when separately authorized.

- [x] Write `test_cli_round_trip` exercising every documented command, conflicts, no-op, invalid flag combinations, stale input, link substitution after review, apply and undo. Assert blocked writes exit 2, valid preview exits 0, no update ID for no-op, and independent undo fingerprint.
- [x] Write `test_guarded_discovery` with fake host preparation. Assert verification happens before acceptance in each direction, failed undo discovery restores updated bytes and verifies the updated binding, and failed reversion retains pending. Verify disabled hosts and unrelated settings remain unchanged.
- [x] Run `uv run --locked python -m unittest discover -s tests -p test_reviewed_freshen_cli.py` for red.
- [x] Dispatch `--candidate` and `--review` exclusively. Require a matching nonempty fingerprint on apply. For rollback require exactly one of `--update` and `--pending`. Recompute inside the guard and after native preparation. Reject missing authorization for a required binding switch. Use the existing preparation and discovery checks on the actual destination in both directions.
- [x] Report configuration, retained local edits, installation, activation and discovery separately. Report recovery ID and location without file contents. Document that the pending guard requires a supporting CLI. Keep ignored activation separate.
- [x] Repeat for green. Commit CLI and integration tests.

### Task 6 — Prove installed behavior and document adoption (R4)

**Files:** Extend `tools/verify_distribution.py`, `docs/updating.md` and `docs/migrating-from-gz-starter.md`. Record evidence in the linked release scope.

- [x] Add `check_reviewed_updates` to the installed artifact check. Run the installed CLI outside the source tree with an invented adopter and verified release inputs. Assert help exposes both modes, two exports agree on content, unresolved apply preserves all files and successful undo restores exact prior content. Assert ordinary freshen remains compatible. Use release_fixture(directory, version) for the target and an embedded historical revision for the base. Never bypass production tag checks or claim an unpublished SHA is published.
- [x] Build with `uv build --no-sources` and run `uv run --locked python tools/verify_distribution.py`. Confirm failures identify missing packaging or behavior. If already green, retain this as a regression check. Report any release-dependent proof unavailable until a verified target exists.
- [x] Document private storage and retirement, opt-in commands, recovery and host limitations. Run the [full checkout gates](../../engineering/verification-policy.md#starter-checkout-gates) against settled inputs and record exact outcomes. Keep pilot acceptance open until independently authorized and verified.
- [x] Commit installed checks and guidance. Reconcile R1–R4 with the scope without editing publication metadata or initiating an adopter trial.
