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

## Guidance verification

The [workspace guide](../adoption.md#antigravity-cli-workspace) uses the exact
lock selections and the discovery scope in this receipt. In a disposable Git
pilot, its shell block staged the published v0.20.0 and v0.29.0 component pairs
from their canonical origins. The v0.29.0 paths held 15 Superpowers and 21
gz-skills skill folders. The block refused a staging directory linked outside
the pilot. The manifest edit exercise restored the paths for the prior lock
and removed only the pilot entries on opt-out. The unrelated manifest fields
and Codex catalog were preserved.

A manifest fixture started with an older Superpowers entry, an already
matching gz-skills entry and unrelated customizations. The documented edit
replaced the old path, kept the matching path once and preserved the
unrelated entries and fields.

A forced fetch failure left a partial Git checkout. The staging command
refused to overwrite that destination. Moving only the partial checkout out
of the pilot let the same locked revision stage successfully and preserved
the prior checkout and manifest.

The current adopter inventory counted 97 executable paths in the ignored
v0.29.0 component pair. The guide therefore keeps the pilot in a separate
checkout and puts ordinary hooks and verification in the development checkout.
The authenticated discovery evidence remains scoped to the CLI and platform
tested above.

### One-level discovery control

A fresh isolated test profile on macOS ARM64 ran Antigravity CLI 1.6.1 with
`--no-server --mode plan`. The synthetic workspace had a direct
`.agents/skills/<name>/SKILL.md` and a deeper
`.agents/skills/collection/<name>/SKILL.md`. Fresh `/skills` sessions at the
root and in a nested directory listed the direct skill and skipped the deeper
one. After `.agents/skills.json` explicitly named the deeper skill folder,
both locations listed both skills. A fresh session in an unrelated Git
checkout listed neither fixture skill.

### Installed guide delivery

The source archive included the guide, and the installed wheel generated the
guide reference in both a new scaffold and an existing-project fixture. The
existing rules were preserved, Codex configuration kept its selected starter
plugin enabled, and Antigravity still required a manually created manifest.
