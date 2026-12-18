# Mandatory Python Adopter Naming and Layout Implementation Plan

> **For agentic workers:** Use `superpowers:executing-plans` for native execution or `superpowers:subagent-driven-development` if selected. Track steps with the checkboxes below.

**Goal** — Deliver the mandatory naming and layout policy to both Python adopter lanes in the planned 0.27.0 minor.

**Architecture** — Deliver policy through the existing adopter fragment, Python guidance and Astral acceptance guide. Project-owned unittest checks enforce layout and direct runtime declarations through the existing routine test entry point.

**Tech stack** — Markdown, locked uv, Ruff, ty, unittest and the installed GZ Lite CLI.

**Spec** — [Mandatory Python adopter naming and layout](../specs/2026-12-17-mandatory-adopter-naming-layout-design.md), blob `a0a81999b353a38e6003641d35d6e59369540695` at `2678dd3`.

The maintainer approved execution in the project conversation on December 17,
2026. The plan uses the existing project-owned delivery and acceptance paths.

## Global constraints

- Apply to lite and heavy Python adopters on managed 3.14 and, where applicable, standalone 3.12 for XPPython3. Record embedded-host evidence separately.
- Keep root Ruff and ty settings, project-owned tests, the existing four hooks, public CLI behavior and the ADR-0002 configuration boundary.
- Keep the starter version mirrors at the published 0.26.0 baseline. The 0.27.0 rollout excludes actual adopter migration and publication. The broader lint proposal, rule quota and publisher-wide lint remediation remain deferred.

## Review focus

- A single-role workspace and a web application with no CLI script can meet the requirements. Explain which example assertions are fixture-specific.
- An unpackaged coordinator needs reviewed reconciliation or an evidenced exception. A standalone project keeps its standalone layout.
- An import may resolve from a root development group, a transitive dependency, or an extra while the importing project lacks its direct runtime declaration. Exercise the existing missing, optional and `TYPE_CHECKING` controls.
- Unknown import ownership and an incomplete source scan fail verification. Exercise the existing missing-map and syntax-error controls. Dynamic imports need inventory and reached-path checks.
- Existing public names and framework spellings may require the existing evidence, owner and revisit process. Keep the relevant compatibility requirement visible in delivered instructions.

## Task 1 — Deliver the adopter requirements

**Files** — `templates/AGENTS-gzlite.MD`, `docs/engineering/python.md`, `docs/engineering/naming-and-layout.md`, `docs/engineering/astral-acceptance.md`, `docs/engineering/astral-alignment.md`, `docs/engineering/astral-migrations.md`, `docs/adoption-0.5.md`, and the generated `src/gzlite/resources/templates/AGENTS-gzlite.MD`. The alignment guide and adoption runbook also carry the revised workspace and matrix requirements.

- [x] Specify stable Ruff `N` at the adopter project root alongside the current selection. Keep ty aligned to the selected family. Verify effective settings in representative source paths and retain a deliberate `N802` or `N999` failure.
- [x] Require packaged roots, role folders, distribution-matching member folders and one root lock for applicable pure Python workspaces. Require project-owned unittest checks for invalid member paths and normalized collisions. Explain how to tailor the fixture to a standalone project, a single-role workspace or a deployable service without a script.
- [x] Require direct `[project.dependencies]` evidence for each importing distribution, including the root and `TYPE_CHECKING` imports. Fail missing or ambiguous ownership and incomplete scans. Require an inventory and reached-path checks for dynamic imports. Link the worked example and require clean installed-artifact evidence.
- [x] Specify adoption timing and exceptions in the fragment and acceptance guide. Existing adopters review and reconcile when taking the policy. Preserve behavior, project authority and public names. Gaps block strict acceptance until resolved or covered by a documented exception.
- [x] Run `uv run --locked python tools/package_resources.py`, then run it with `--check`. Expect a current mirror and inspect the diff for the fragment-only resource change.

## Task 2 — Qualify the delivered policy

**Inputs** — Task 1's generated fragment, `examples/field-workspace/README.md` and the existing `baselines/xplane` checkout gate. Retain results in the rollout handoff and reference the worked evidence.

- [x] Reproduce the existing positive controls, deliberate Ruff/ty and unittest failures, and clean installed-wheel checks in the invented workspace. Verify each deliberate failure reaches the expected diagnostic and restore the fixture for the final passing gate.
- [x] Check the standalone X-Plane baseline on its exact managed pin and verify the declaration approach uses APIs available in 3.12. Preserve embedded XPPython3 and Backplane status until independently qualified.
- [x] Run the [full starter checkout gate](../../engineering/verification-policy.md#starter-checkout-gates) on the final candidate, including both catalog and packaged-resource checks. Verify that an installed starter writes the revised fragment through the public CLI and that the installed fragment contains the naming, layout and declaration requirements.
- [x] Inspect the final scope against the rollout design, confirm all 0.26.0 mirrors agree, and record the candidate checks separately from the publisher's cognitive baseline and host evidence. Keep release acceptance conditional wherever evidence remains open.
