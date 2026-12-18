# House naming and layout enforcement pilot

Status **Approved December 17, 2026**. The maintainer approved this pilot in
the project conversation after reviewing its purpose and acceptance checks.
Published baseline is GZ Lite 0.26.0,
`v0.26.0` at `e262de8495a8c1e75c03095137ad286bb2988f84`. The roadmap’s
house naming and layout milestone governs this pilot. A worked example and
qualification evidence leave the next release target open. A subsequent
mandatory adopter policy would be minor work, targeting 0.27.0 over this
baseline if selected. The pilot is complete when the checks below are
reproducible and the findings are recorded beside the worked migration.
[Roadmap](https://github.com/tvproductions/gzlite/blob/v0.27.0/ROADMAP.md#mandatory-python-adopter-naming-and-layout) ·
[Published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.26.0)

## Approaches

- Pilot the Ruff naming rules in one invented workspace, keep the reviewed ty
  baseline, and enforce layout and declarations through the existing unittest
  hook. This tests each rule at the point it can detect a violation and keeps
  remediation confined to the worked migration. This is the proposed approach.
- Apply the entire November Ruff and ty proposal in the pilot now. This would
  exercise a larger rule set, including unrelated lint categories, and require
  a new review of the old ty severity list against the current rule inventory.
  Use the measured coverage and findings to evaluate that rollout separately.

## Scope

Create an invented brownfield pure-Python workspace with a packaged root, one
CLI application, and one typed library. Move the members into
`applications/` and `libraries/`. Give the member folders the same kebab-case
names as their distributions, keep the existing snake_case imports under
`src/`, and preserve the application command, import names, and observable
output. Keep uv_build, the shared lock, and root-owned Ruff and ty configuration.
Use the selected Astral CPython 3.14.11 baseline and four routine hook categories.
The existing layout policy already assigns tooling and declaration ownership.
[House layout and dependency rules](../../engineering/naming-and-layout.md#12-packaged-root-and-role-folders) ·
[uv workspace behavior](https://docs.astral.sh/uv/concepts/projects/workspaces/) ·
[uv build backend](https://docs.astral.sh/uv/concepts/build-backend/)

Enable Ruff’s stable `N` family in the pilot, with no `ALL` or preview
selection. Keep the current ty analysis and error policy. Use a fixture-owned
unittest contract to check layout, normalized name collisions, and each
package’s direct runtime declarations. Include static `TYPE_CHECKING` imports,
require explicit mapping for external and sibling distributions, and fail on
unmapped imports or incomplete discovery. Run deptry separately on demand.
The invented workspace uses static imports. Its results make no claim about
dynamic imports in real projects.
[Ruff rule selection](https://docs.astral.sh/ruff/linter/#rule-selection) ·
[Ruff module naming](https://docs.astral.sh/ruff/rules/invalid-module-name/) ·
[ty configuration](https://docs.astral.sh/ty/configuration/) ·
[Declaration contract](../../engineering/naming-and-layout.md#15-check-each-members-declared-imports)

## Rule coverage and rollout

Read-only reconnaissance on December 17 used locked Ruff 0.17.7 and ty 1.4.0.
Ruff currently enables 227 of 815 stable rules. Adding `N` enables 243 of 815.
The November selector list enables 541 of 815. ty defaults with the root rule
overrides enable 146 of 162 stable rules. Count enabled stable identifiers
against each pinned tool’s stable inventory, including warnings that fail the
check, and exclude preview, deprecated, and removed rules. Treat the majority
as a measured rollout criterion under review. The pilot makes no quota a gate.

The publisher’s naming-only scan found four diagnostics. Three are names of
unittest override methods and one is the `RollbackIncomplete` exception.
Preserve compatibility and exact framework method names when assessing any
broader activation. The pilot excludes publisher-wide remediation, shared
starter setting changes, live adopter edits, and native activation.
[November qualification and remediation evidence](../../evidence/2026-11-14-naming-layout-proposal.md)

## Acceptance

- Show the before/after paths and declarations. The command, imports, and
  output agree before and after the migration. Prove clean installed imports
  outside the checkout using the built wheels, and verify the library’s
  `py.typed` marker and the application wheel’s direct dependency metadata.
- From the root and both member directories, exercise Ruff and ty against
  known good and bad source. Deliberate module and function spelling errors
  produce `N999` and `N802`. A deliberate type violation fails with the
  expected diagnostic. Run the four normal hooks on the migrated workspace.
- Through the unittest hook, prove that an invalid member path and a missing
  direct runtime dependency fail. Exercise both an external dependency and
  the sibling library while they remain installed in the shared environment.
  Confirm optional or dev-only metadata cannot satisfy a runtime declaration,
  including imports under `TYPE_CHECKING`. Verify passing controls and capture
  each deliberate failure’s diagnostic and exit status.
- Record tool versions, observed results, and the boundaries of the exercised
  macOS workspace. Report release and adoption evidence outside the pilot as
  pending where applicable. Compare scope with the publisher’s existing failed
  cognitive measurement, and keep the pilot’s cognitive result conditional if
  no separate qualified measurement exists.
[Astral adoption acceptance](../../engineering/astral-acceptance.md) ·
[Publisher cognitive baseline](../../evidence/2026-12-14-gz-mindload-qualification.md)
