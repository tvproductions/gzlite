# Antigravity CLI onboarding plan

> Backlog draft. After scope selection and separate ADR approval, use
> `superpowers:executing-plans` or `superpowers:subagent-driven-development`
> for the selected work. Native promotion has its own evidence gate.

**Goal.** Qualify opt-in `agy` workspace compatibility and establish the
conditions for first-class `agy` support.

**Architecture.** The adopter bundle lock supplies exact Git revisions. A
workspace manifest lists repository-relative skill paths for Tier 1. A future
native adapter may manage local plugin paths after proving scope and precedence.

**Tech stack.** `agy`, Git, existing Python and uv tooling, unittest for native
adapter behavior, and a disposable OS profile for authenticated acceptance.

**Spec.** [Shared harness design](../specs/2026-12-09-agy-and-muse-harness-design.md) ·
[Proposed ADR-0012 edition 1](../specs/ADR-0012-001-provision-additional-harnesses-at-repository-scope.md)

## Tier 1 — workspace compatibility

Estimate **2–4 engineering days** with a test identity available and **about
half a day per affected release**. Author four guidance edits, a receipt and
the generated fragment mirror. The optional manifest lives in the adopter.

- [ ] Use an invented Git project with repository-local ignored checkouts at
  `.gzlite/native/agy/<component>/<full-sha>/`. Compare Git origin and `HEAD`
  with `.gzlite/bundle.lock.json` and reject dirty trees or paths that resolve
  outside the project. Add `.agents/skills.json` entries for the two `skills/`
  directories, merging existing entries. Preserve the Codex catalog and
  existing `AGENTS.md` and `GEMINI.md` content.
- [ ] Qualify `agy 1.5.27` on macOS ARM64 in a disposable OS profile with
  independent, authorized sign-in. Verify containment before sign-in, allow
  only the needed network and local endpoints, and keep credentials and
  normal-home state outside the fixture. Run fresh root and nested CLI
  sessions with `/skills` and capture effective names and source paths.
  Use `-p --output-format stream-json --settings <fixture>` for a rule and
  skill invocation sentinel. Verify that an outside Git project has none of
  the fixture's rules or selected skills. Treat an auth prompt, empty plugin
  inventory or model narration alone as insufficient evidence.
- [ ] Exercise a nested-only rule, one-level skill and nested collection
  negative control, a missing checkout, a duplicate inherited skill, and a
  mixed Codex/`agy` project. Expect 15 Superpowers and 21 gz-skills sources
  from the selected SHAs where the full stack is claimed. Verify Codex's
  selection separately. Check current rule sizes and confirm the inlined
  fixture instructions, including after nested discovery.
- [ ] Add an Antigravity CLI workspace subsection to `docs/adoption.md` and
  link it from `docs/adoption-workflow.md`, `README.md`, and the adopter
  instructions in `templates/AGENTS-gzlite.MD`. Explain one-level discovery,
  the rule budget, local provisioning, removal of only managed manifest
  entries, rollback to the prior exact-SHA paths, and the update runbook.
  Changes ship as opt-in guidance with platform-specific evidence. Record the
  probe commands, versions, paths, outcomes and UNKNOWNs in `docs/evidence/`.
- [ ] Regenerate with `uv run --locked python tools/package_resources.py`,
  confirm `uv run --locked python tools/package_resources.py --check` and
  `uv run --locked gzlite validate`, and run the checkout gates for the
  selected release. Existing host choices and native catalogs retain their
  current interfaces.

## Tier 2 — promotion and implementation boundary

Estimate **2–3 engineering weeks** plus upstream lead time and **1–2 days per
affected release**. Confirm repository-scoped activation and duplicate handling
before adding public CLI choices. If personal sources defeat the project
binding, retain pending status and return the exact precedence case for review.

- [ ] Validate exact local plugin directories with
  `agy plugin validate <directory> --strict --json`. Prefer `.agents/plugins.json`
  paths into separately staged native packages. Demonstrate distinct target
  revisions across two workspaces, root/nested/outside activation, documented
  duplicate handling, and no user installation. Require a validated gz-skills
  native artifact, a qualified Superpowers pin, and a GZ Lite plugin with
  `.antigravity-plugin/plugin.json` and the existing update skill. Account for
  every strict warning. Leave Codex's marketplace file intact.
- [ ] After promotion is selected, add an `agy_native.py` host adapter and
  integrate the host binding at the files mapped in the shared design.
  `configure` declares the binding, `localize` repairs managed entries at the
  existing pin, `status` reports static state, and explicit native verification
  reports runtime readiness. Keep `--prepare-native` gated on reviewed apply
  if the host's preparation is needed before switching. A post-switch failure
  restores the old binding. Removal detaches only entries owned by GZ Lite.
- [ ] Extend `tests/test_native_hosts.py`, `test_native_scope.py`,
  `test_native_identity.py`, `test_migrate.py`, `test_freshen.py`,
  `test_history.py`, `test_verification.py`, `test_adr_policy.py`,
  `test_catalog.py`, `test_release_check.py`, and `test_path_contract.py`
  where the changed behavior reaches them. Add `tests/test_agy_native.py` for
  exact pin checks, collisions, unavailable binaries, stale fingerprints,
  rollback, retries, and unsupported scope. Preserve historical fixtures.
  Cover the installed wheel in `tools/verify_distribution.py`.
- [ ] Recheck resource/catalog parity and run the full checkout gates.
  Record fresh CLI inventory, `gzl-update` invocation, representative SP and
  gz-skills behavior, cold install, update, rollback, removal and outside
  controls for each claimed version/platform. Keep other clients and
  Backplane outside this promotion.
