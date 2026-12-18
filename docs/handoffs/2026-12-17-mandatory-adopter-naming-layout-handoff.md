# GZ Lite mandatory adopter naming and layout handoff — December 17, 2026

## Resume here

The maintainer selected mandatory rollout of the completed naming and layout
pilot for both Python adopter lanes. The selected minor target is **0.27.0**.
The maintainer approved proceeding with the
[rollout design](../superpowers/specs/2026-12-17-mandatory-adopter-naming-layout-design.md)
and its [implementation plan](../superpowers/plans/2026-12-17-mandatory-adopter-naming-layout.md)
in the project conversation. The rollout uses the existing adopter instructions,
Python policy and Astral acceptance guide. A19 records the new verification
obligations for both Python lanes.

The [worked workspace](../../examples/field-workspace/README.md#observed-qualification)
owns the pilot evidence. Publisher-wide lint changes, the broader Ruff and ty
proposal and the rule quota remain deferred.

## Rollout verification

The candidate delivers the mandatory naming, layout and direct runtime
declaration guidance in the generated instructions, with A19 in the Astral
acceptance matrix. The publisher's four hooks, bundle and both native catalog
checks, packaged-resource parity, source-independent build and isolated
distribution verifier passed. The prior publisher test run reported 556 tests
with two skips. The final four-hook run passed after the reviewed files settled.
A clean installed CLI wrote the revised guidance using an invented release
fixture. The published 0.26.0 fragment failed the new-content control.

The managed Python 3.14.11 worked workspace passed its four hooks and effective
Ruff and ty checks at the root and in both member roles. Deliberate controls
rejected invalid names and types, invalid member paths, normalized distribution
collisions, missing runtime declarations for root and member imports,
optional/dev-only and `TYPE_CHECKING` dependency omissions, ambiguous and
missing ownership, malformed source and missing configured members. After
restoration the suite passed. Independent and combined clean wheel installs
verified public behavior and declared requirements.

The standalone X-Plane baseline and the declaration check's syntax and
standard-library API probe passed on managed Python 3.12.16. Embedded XPPython3
and Backplane acceptance remain open. The publisher's locked cognitive
measurement still reported 60 functions above 15, with zero measurement
errors. The rollout changed no Python in that measured scope. Release
acceptance remains conditional.
[Implementation plan](../superpowers/plans/2026-12-17-mandatory-adopter-naming-layout.md) ·
[Acceptance matrix](../engineering/astral-acceptance.md#requirement-and-evidence-matrix) ·
[Worked controls](../../examples/field-workspace/README.md#exercise-the-enforcement) ·
[Publisher preflight](../evidence/2026-12-16-0.26.0-release.md#december-17-release-analysis)

## CLI qualification

The maintainer set native qualification scope to CLI harnesses and tools.
The roadmap and native guidance carry that decision. The attached
qualification records cover Claude Code project-scoped discovery, its
explicit nested-directory control, and OpenCode nested-server discovery.
Codex CLI discovery and invocation evidence is in the earlier macOS receipt.
Windows CLI, embedded XPPython3 and Backplane evidence remain open.
[Roadmap](../../ROADMAP.md#close-remaining-nativeplatform-proof-gaps) ·
[Claude Code](../evidence/2026-12-17-claude-code-project-discovery.md) ·
[OpenCode](../evidence/2026-12-17-opencode-nested-discovery.md) ·
[Codex CLI](../evidence/2026-12-17-native-platform-discovery.md#codex-cli-01780-passed)

## Release and checkout

The published baseline is `v0.26.0` at
`e262de8495a8c1e75c03095137ad286bb2988f84`. Version mirrors remain at 0.26.0
until an authorized release commit. The rollout work is based on synchronized
`main` at `2678dd39e8c85b76cbf5d16a2cc1c58c646b938e`. An isolated Codex CLI
0.178.0 profile verified the exact tracked catalog after that fast-forward. It found
all four required sync and development skill identities and 37 selected
skills at the root and in `src/`, with zero from the catalog outside.

On resume, fetch `origin/main`, verify the published tag, and check `Check
starter` for the exact tip. Known publisher cognitive findings are retained
in the release acceptance record. The earlier overlapping roadmap review is
preserved in a local stash, and the superseded December 16 preview drafts
remain local.
[Published release evidence](../evidence/2026-12-16-0.26.0-release.md) ·
[Version procedure](../versioning.md#required-version-decision-procedure)
