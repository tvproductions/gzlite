# Codex Migration Readiness Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans or superpowers:subagent-driven-development to implement this plan task-by-task.

**Goal.** Prepare the reviewed Codex binding and verify it before a migration closes its rollback transaction.

**Architecture.** The shared drift workflow owns preview, revalidation and rollback. `gzlite.codex_native` adapts the native Codex CLI and app server. The adopter can still apply files independently.

**Spec.** [Codex migration readiness](../specs/2026-12-02-codex-migration-readiness-design.md)

## Global constraints

Preserve the reviewed fingerprint, exact catalog and component pins, project trust, user activation, disabled Backplane, and the project's current migration targets. Use managed Python 3.14.10, locked uv, and unittest. Native verification may populate the named Codex cache. This plan authorizes no release or adopter rollout.

## Tasks and review focus

- [x] Add public CLI tests in `tests/test_freshen.py` and `tests/test_migrate.py`. Expect failure until previews expose `codex_native`, and both commands accept `--prepare-native codex` only during reviewed apply. Cover an absent host, stale fingerprint, and a failed final verification that restores the original binding and preserves saved copies.
- [x] Add `gzlite.codex_native` for trusted-scope checks, candidate refresh, exact installed source verification, fresh discovery, and outside controls. Exercise missing/wrong pins, an unsupported host and cached retries with controlled native results. Qualify with the real CLI in a disposable profile using published 0.18.2 and 0.19.0 snapshots.
- [x] Wire the transaction in `drift.py`, `cli.py`, `freshen.py` and `migrate.py`. Compare the fingerprint again after preparation and perform final discovery inside `_apply_writes` before cleanup. Run the affected unittest modules and the checkout gate. Update the adopter procedure, changelog and existing release-scope record.

[Verification evidence](../../evidence/2026-12-08-codex-migration-readiness.md)
