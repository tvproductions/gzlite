# Antigravity CLI workspace qualification — December 20, 2026

Antigravity CLI 1.6.1 ran on macOS ARM64 with isolated HOME and XDG directories,
the approved test sign-in, and no shared CLI server. The fixture used the
[workspace approach](../decisions/ADR-0012-001-provision-additional-harnesses-at-repository-scope.md).
It contained a repository root, nested project directory, and unrelated Git
workspace. The CLI used the documented `entries` array in
`.agents/skills.json` to resolve exact repo-relative `skills/` directories.

| Control | Observed result |
| --- | --- |
| Root and nested `/skills` | Both reported 36 workspace skills at the pinned sources. The Superpowers entry resolved to `522986dabe61efd8bee711a6ffe30df679cf6195` and the gz-skills entry to `d61f9805e63b261508f5507802e07bb3b18d658b`. |
| Outside and missing staged checkouts | Neither workspace reported any selected skills. |
| Rule probes without tools | The root returned its own sentinel, the nested session returned both sentinels, and the outside session returned neither. |
| Selected skill invocation | The model's file-read tool returned the selected Superpowers entry from its exact recorded path. A subsequent redundant shell check was denied by plan mode. |
| A personal duplicate placed in the isolated profile | The tested inventory still selected the workspace source. This case did not show the personal override documented for some CLI skill locations. |
| Mixed workspace with Codex | Codex 0.179.0 found 43 skills at the root and in the nested directory and no duplicate names. Its entry skills came from the installed, tracked 0.20.0 catalog at Superpowers 7.0.2 and gz-skills 0.15.1. The outside Codex profile found six unrelated built-in skills. Antigravity's manifest and Codex's catalog resolved their independently selected sources. |

Both checkouts matched their lock selections and canonical origins before
qualification. Native installation, update, and rollback remain outside
this workspace receipt. For workspaces with existing personal or other host
skills, inspect inventory and verify the effective source before claiming
the selected pin. [Antigravity customization discovery](https://antigravity.google/docs/customization-discovery/)
