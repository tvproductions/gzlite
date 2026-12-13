# Checkout-local Codex activation implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal** — Preserve working skills across ordinary pulls after explicit conversion.

**Architecture** — Git carries a reviewable source. GZ Lite reconciles a local effective file using the existing native verifier and a recoverable replacement.

**Tech stack** — Managed CPython 3.14.11, locked uv, unittest, Git, Codex CLI.

**Spec** — [Approved design](../specs/2026-12-13-codex-local-activation-design.md) and [ADR-0016 edition 1](../../decisions/ADR-0016-001-separate-codex-activation-from-git.md).

## Global constraints

Keep legacy defaults, both adopter lanes, publisher independence, project trust and unrelated settings intact. No global hooks, user writes, implicit activation or real checkout conversion. Do not enable Backplane. Use invented fixtures. Run the named unittest module after writing each failing case and after implementation with `uv run --locked python -m unittest discover -s tests -p 'test_codex_activation.py' -v`. Confirm failure for the specified reason. Commit each verified task with normal hooks.

## Review focus

1. Status with no Codex binary must remain usable and report unknown discovery.
2. Private settings and comments must survive without appearing in reports.
3. A concurrent edit during rollback must survive.
4. A skipped conversion must be recoverable without any loaded skill.
5. A previously working profile must remain usable offline after a direct pull.

## Task 1 — Read-only status and review

- [x] In `tests/test_codex_activation.py`, exercise `gzlite codex-activation --project ROOT` against legacy, empty, current and stale disposable checkouts. Assert a missing binary yields unknown, an older publisher pin is allowed, and no files or caches change. Reject symlink escapes, tracked effective files in converted mode and mismatched release commits.
- [x] In `src/gzlite/cli.py` route to new `src/gzlite/codex_activation.py` function `preview(root: Path) -> dict[str, object]`. Read tracked `.codex/config.source.toml` and local `.codex/config.toml`. Verify exact release and catalog using `releases.py` and `catalog.py`. Report desired, effective, observed, pending reasons, redacted changes and a fingerprint over HEAD, settings, prior state and trust. Distinguish unobserved from verified. Avoid triggering downloads during preview.
- [x] Verify JSON omits fixture secrets and the index, worktree and user preferences are unchanged.

## Task 2 — Prepare a safe replacement

- [x] Add cases for divergent local disables, overlapping settings, preserved comments, duplicate skills, offline preparation, changed HEAD, tampered pins and changed trust. Assert no write on every refusal.
- [x] Add `candidate(base: bytes, local: bytes, desired: bytes) -> bytes` in `src/gzlite/codex_candidate.py`. Use the prior verified source for three-way comparison. Preserve untouched TOML bytes and reject ambiguous rewrites. Require separate resolution of activation conflicts.
- [x] Require `--apply --fingerprint HASH --prepare-native codex`. Reuse `codex_native.Binding` and `Preparation.prepare()` with temporary overrides. Verify the full selected skill set and installed revisions. Reject stale inputs immediately before writing.
- [x] Verify fresh, nested and outside probes against isolated profiles. Confirm failed preparation retains the prior file and enabled sources.

## Task 3 — Atomic switch and recovery

- [x] Inject termination before and after replacement, failed final discovery, competing writers, rollback failure and missing initial file. Assert exact prior bytes or absence, conflict preservation and idempotent retry.
- [x] In new `src/gzlite/codex_recovery.py` implement `recover(root: Path) -> str` and `replace_verified(root: Path, candidate: bytes, verify: Callable[[], None]) -> None`. Serialize the full apply per checkout. Keep private backup, source identity and digests in checkout-specific Git metadata. Flush state before same-filesystem atomic replacement from private Git metadata. Preserve permissions.
- [x] Invoke `Preparation.verify()` without overrides before accepting. Recheck ownership before restoration. If ownership is uncertain retain both copies and report recovery instructions. Require explicit recovery for interrupted apply, keeping status read-only.
- [x] Prove retry restores or completes without rewinding Git or touching the outside control.

## Task 4 — Conversion and adoption

- [x] Recreate the [first-pull hazard](../../evidence/2026-12-13-codex-sync-replay.md#conversion-hazard) in disposable clones. Cover dirty local edits, prepared cutover, skipped preparation, explicit recovery from a reviewed prior commit and cold bootstrap.
- [x] Add reviewed `--save-prior` and `--recover-from COMMIT` modes to the same command. Preserve prior bytes privately before conversion. Recover only verified prior tracked content or the saved backup. Refuse unknown local edits. Document independent trusted CLI access before any conversion.
- [x] Integrate source selection into `src/gzlite/native.py`, `drift.py`, the common freshen and migrate planner, `cli.py` and `verification_artifacts.py`. Converted projects manage only the source in Git. Require a reviewed conversion diff with the exact ignore rule. Preserve file-only behavior and keep the publisher free of adopter state.
- [x] Test lite and heavy fixtures, configure, migrate, freshen and localize.
- [x] Verify ordinary and managed pulls change only desired state until authorized reconciliation. Exercise offline old-only discovery and recovery without skills.

## Task 5 — Qualification and release boundary

- [x] Update `AGENTS.md`, `docs/structure.md`, `docs/adoption.md`, `docs/engineering/verification-policy.md` and managed guidance. Check drift even when old skills load. Preserve status and recovery access. Regenerate affected mirrors and test installed artifacts.
- [x] Run [checkout gates](../../engineering/verification-policy.md#starter-checkout-gates), including resource parity and both catalog checks. Verify no implicit activation in the legacy path.
- [ ] On two independent machines compare empty, old-only and prepared profiles before and after direct and managed pulls. Record fresh root, nested and outside skill paths, installed revisions, user settings and retry outcomes. Keep Desktop evidence separate.
- [x] Report unverified hosts and failures. Keep publisher conversion blocked until qualification and coordinated recovery are complete. Tooling delivery and live cutover are separate decisions.
