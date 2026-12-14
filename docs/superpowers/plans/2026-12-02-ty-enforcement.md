# ty 1.0 Enforcement Implementation Plan

> **For agentic workers:** Use `superpowers:executing-plans` to implement this plan task by task.

**Goal** Strengthen the existing locked ty gate on both publisher Python baselines and provide a migration path for lite and heavy adopters.

**Architecture** Keep ty settings in each standalone project's root `pyproject.toml`. Use the same checker in development, hooks, and CI. Keep runtime validation at external data boundaries and explicit types on public contracts.

**Tech stack** ty 1.0.0, uv, Ruff, unittest, Python 3.14.10 and standalone Python 3.12.16.

**Governing scope** [Roadmap release scope](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md#ty-10-enforcement)

## First increment

- [x] Extend the invented X-Plane verifier in `tools/verify_xplane_baseline.py` with a warning and a generic `type: ignore` that must each exit 1. The verifier initially failed because the generic ignore suppressed the error.
- [x] Enable `respect-type-ignore-comments = false`, `error-on-warning = true`, and error severity for `disjoint-cast`, `redundant-condition`, and `unused-ignore-comment` in the root and standalone X-Plane `pyproject.toml` files.
- [x] Cover malformed `starter_plugins` values at the bundle validation seam in `tests/test_starter.py`. Preserve the rejection of integer `1` as a boolean. Add an explicit list shape guard in `src/gzlite/cli.py` and enable `strict-equality-semantics = true` in both baselines. The locked ty gate and the standalone X-Plane verifier passed.
- [x] Document how both adopter lanes apply the settings in their own locked environments. Update the worked example's instructions and verify it through the single root gate. Check that the hook runs when only `pyproject.toml` changes.
- [x] Reconcile the approved 0.17.0 target across the bundle, package, lock, plugin manifests, catalogs, and generated resources. Include the published 0.16.0 revision in the history used by `freshen`.

On December 2, the working-tree checks passed against the current 0.16.0
mirrors. The four hooks ran 406 unittest cases with two skips. The checker
suite ran 43 cases. Bundle validation, wheel-resource parity, build, isolated
installed checks and the standalone X-Plane verifier also passed. Verification
used an offline copy of the needed uv cache entries. Live GitHub release
verification, fresh native discovery, and the embedded simulator remain unverified.

## Follow-up increments

- [x] Resolve the 29 initial `unsound-return` diagnostics. Validate external values before returning typed fields and annotate constructed results. Enable the rule across the configured root scope.
- [x] Resolve the 34 initial strict generic narrowing diagnostics. Preserve opaque project-owned fields and require concrete shape and value checks before acting on fields the starter owns.
- [x] Resolve the 151 initial `missing-type-argument` diagnostics. Record concrete element and record types where known. Dynamic configuration and recorder payloads retain their heterogeneous values at the parsing and serialization seams.
- [x] Qualify `return-type-inference = "always"` for product source, tests, and tooling. Resolve the 23 initial diagnostics and keep explicit public return types.
- [x] Prove the four new settings in the standalone Python 3.12 verifier with a diagnostic control for each.
- [x] Record the final 0.17.0 checkout, resource, and installed-artifact verification.

The December 2 candidate passed the four routine hooks with 409 unittest
cases and two skips, the 43-case checker suite, resource and history parity,
bundle validation, both publisher lock checks, wheel and source builds, and
isolated installed verification. The 0.16.0 Claude fixture upgraded with its
Python settings preserved and reported current on repeat. The standalone
3.12.16 verifier passed all four new negative controls. The local release
check reports `version-ahead` for the unpublished 0.17.0. Hosted CI, fresh
native discovery, real adopters, and embedded XPPython3 remain unverified.

For each follow-up, record effective configuration, findings and their resolution or a narrow evidenced exception. Run the owning regression tests, root gates and affected adopter or standalone controls before making a setting mandatory. Keep the XPPython3 runtime result separate from the standalone verifier.
