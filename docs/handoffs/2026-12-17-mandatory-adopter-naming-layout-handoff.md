# GZ Lite mandatory adopter naming and layout handoff — December 17, 2026

## Resume here

The maintainer selected mandatory rollout of the completed naming and layout
pilot for both Python adopter lanes. The selected minor target is **0.27.0**.
The exact [rollout design](../superpowers/specs/2026-12-17-mandatory-adopter-naming-layout-design.md)
was presented for approval. That approval remained pending at this checkpoint.
Check the project conversation for the decision. Once approved, use
`superpowers:writing-plans` to turn the design's adoption and verification
requirements into an implementation plan. Use the existing adopter
instructions, Python policy and acceptance guide as the delivery surfaces.

The [worked workspace](../../examples/field-workspace/README.md#observed-qualification)
owns the pilot evidence. Publisher-wide lint changes, the broader Ruff and ty
proposal and the rule quota remain deferred. This checkpoint saves scope and
design. Implementation and the rollout acceptance checks are pending.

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
until an authorized release commit. This checkpoint follows fetched `main`
at `e6d01035694eb9b374d52a6f46dd0c8012558519`. An isolated Codex CLI 0.178.0
profile verified the exact tracked catalog after the fast-forward. It found
all four required sync and development skill identities and 37 selected
skills at the root and in `src/`, with zero from the catalog outside.

On resume, fetch `origin/main`, verify the published tag, and check `Check
starter` for the exact tip. Known publisher cognitive findings are retained
in the release acceptance record. The earlier overlapping roadmap review is
preserved in a local stash, and the superseded December 16 preview drafts
remain local.
[Published release evidence](../evidence/2026-12-16-0.26.0-release.md) ·
[Version procedure](../versioning.md#required-version-decision-procedure)
