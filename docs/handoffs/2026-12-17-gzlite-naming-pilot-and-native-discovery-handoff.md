# GZ Lite naming pilot and native discovery handoff — December 17, 2026

Continue with the [mandatory adopter naming and layout handoff](2026-12-17-mandatory-adopter-naming-layout-handoff.md).

## Earlier resume point

Complete the Codex Desktop check on a host where the app can be operated.
The available automation denied access before the app opened. Capture picker
discovery, invocation of `gzlite:gzl-update`, and the outside-project control
in fresh Desktop sessions. The terminal client already passed discovery and
the model invocation control. If Desktop access is still unavailable at
resume, the next actionable host gap is Claude Code’s missing project-scoped
catalog and plugins. Resolve registration and installation with the project
owner before retrying discovery. [Historical Desktop procedure](https://github.com/tvproductions/gzlite/blob/e6d01035694eb9b374d52a6f46dd0c8012558519/docs/structure.md#codex-desktop-qualification) ·
[Native results and limits](../evidence/2026-12-17-native-platform-discovery.md)

The naming and layout pilot is complete. Broader adopter enforcement, the
Ruff and ty majority-rule proposal, and remediation scope remain a maintainer
decision. The roadmap retains those choices and the remaining platform work.
[Worked migration](../../examples/field-workspace/README.md) · [Roadmap](../../ROADMAP.md)

## Save point and verification

- `195e276` adds the worked naming and layout migration. The pilot and
  publisher hooks passed. The pilot also verified the deliberate failures,
  installed wheels, and cognitive ceiling of 15 with a maximum score of 13.
  [Pilot evidence](../../examples/field-workspace/README.md#observed-qualification)
- `4dfdecc` adds the Desktop qualification procedure. `35fe21a` records the
  macOS native results. Codex CLI 0.178.0 passed the root, nested, and outside
  controls and the read-only model test. OpenCode 2.5.1 loaded both exact
  plugin pins at the workspace root, and the outside control showed no
  leakage. Queries issued from `src/` resolved to the workspace root. Claude
  Code 2.1.351 reported no selected marketplace or enabled project plugins.
  [Host qualification evidence](../evidence/2026-12-17-native-platform-discovery.md)

Before this handoff commit, fetched `origin/main` was
`fa9448de7a70aba85f8137aee7a1084471c8f7ac` and local `main` was three
commits ahead with a clean tree. Fresh isolated Codex discovery verified the
selected `gzlite-0-20-0` catalog and all four required sync and development
skill identities at the root and under `src/`. The outside control returned
zero from that catalog. Installed revisions matched and the user, project,
and isolated profile configuration hashes were unchanged. The normal profile
still has the inherited `gzfactory-development` manifest failure recorded in
the post-release handoff. On resume, verify the fetched tip and the `Check
starter` run for its exact SHA. [Previous handoff](2026-12-17-gzlite-0.26.0-post-release-handoff.md)

## Release and scope

The published baseline remains **0.26.0**, with annotated `v0.26.0` peeling
to `e262de8495a8c1e75c03095137ad286bb2988f84`. The starter’s version mirrors,
lock, and installed CLI agree. The next target is **unselected**. Publication
and broader release acceptance have separate gates. The publisher preflight
still records 60 cognitive violations above 15. Embedded XPPython3 and
Backplane acceptance remain open, and Backplane stays disabled. The two open
GitHub proposals remain unmilestoned. [Published release](https://github.com/tvproductions/gzlite/releases/tag/v0.26.0) ·
[Release acceptance record](../evidence/2026-12-16-0.26.0-release.md) ·
[Pydantic Settings #15](https://github.com/tvproductions/gzlite/issues/15) ·
[Go tier #21](https://github.com/tvproductions/gzlite/issues/21)
