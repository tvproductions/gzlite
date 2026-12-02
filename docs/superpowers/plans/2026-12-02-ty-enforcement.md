# ty 1.0 Enforcement Implementation Plan

> **For agentic workers:** Use `superpowers:executing-plans` to implement this plan task by task.

**Goal** Strengthen the existing locked ty gate on both publisher Python baselines and provide a migration path for lite and heavy adopters.

**Architecture** Keep ty settings in each standalone project's root `pyproject.toml`. Use the same checker in development, hooks, and CI. Keep runtime validation at external data boundaries and explicit types on public contracts.

**Tech stack** ty 1.0.0, uv, Ruff, unittest, Python 3.14.10 and standalone Python 3.12.16.

**Governing scope** [Roadmap release scope](../../../ROADMAP.md#ty-10-enforcement)

## First increment

- [x] Extend the invented X-Plane verifier in `tools/verify_xplane_baseline.py` with a warning and a generic `type: ignore` that must each exit 1. The verifier initially failed because the generic ignore suppressed the error.
- [x] Enable `respect-type-ignore-comments = false`, `error-on-warning = true`, and error severity for `disjoint-cast`, `redundant-condition`, and `unused-ignore-comment` in the root and standalone X-Plane `pyproject.toml` files.
- [x] Cover malformed `starter_plugins` values at the bundle validation seam in `tests/test_starter.py`. Preserve the rejection of integer `1` as a boolean. Add an explicit list shape guard in `src/gzlite/cli.py` and enable `strict-equality-semantics = true` in both baselines. The locked ty gate and the standalone X-Plane verifier passed.
- [x] Document how both adopter lanes apply the settings in their own locked environments. Update the worked example's instructions and verify it through the single root gate. Check that the hook runs when only `pyproject.toml` changes.
- [ ] Reconcile the pending release target and mirrors after approval. Validate the bundle and both catalogs, run the four routine hooks, and check wheel resources and installed behavior on the selected candidate.

On December 2, the working-tree checks passed against the current 0.16.0
mirrors. The four hooks ran 406 unittest cases with two skips. The checker
suite ran 43 cases. Bundle validation, wheel-resource parity, build, isolated
installed checks and the standalone X-Plane verifier also passed. Verification
used an offline copy of the needed uv cache entries. Live GitHub release
verification, fresh native discovery, and the embedded simulator remain unverified.

## Follow-up increments

- [ ] In the worked application example and `src/gzlite` catalog, lockfile, and settings readers, run `uv run --locked ty check --error unsound-return --output-format concise`. The intake probe reported 29 diagnostics across the root. Validate external values at the boundary and add owning tests for malformed input and preserved valid behavior. Enable the rule globally after the entire configured root scope passes.
- [ ] Run `uv run --locked ty check -c 'analysis.strict-generic-narrowing=true' --output-format concise`. The intake probe reported 34 diagnostics. Reuse the validated types from the prior increment and ensure both supported baselines pass before enabling the setting.
- [ ] Run `uv run --locked ty check --error missing-type-argument --output-format concise`. The intake probe reported 151 diagnostics. Specify real element types, starting with product code and the worked example, then reconcile tests and tools. Enable the rule after the full root gate passes.
- [ ] Run `uv run --locked ty check -c 'analysis.return-type-inference="always"' --output-format concise`. The intake probe passed for `src` and the worked example and reported 23 diagnostics with tests and tooling included. Try a source-scoped `[tool.ty.overrides.analysis]` first. Preserve explicit public return types. Expand coverage after reviewing inferred types in tests and tooling.

For each follow-up, record effective configuration, findings and their resolution or a narrow evidenced exception. Run the owning regression tests, root gates and affected adopter or standalone controls before making a setting mandatory. Keep the XPPython3 runtime result separate from the standalone verifier.
