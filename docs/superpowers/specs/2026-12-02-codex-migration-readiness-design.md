# Verify Codex discovery before accepting a migration

## Problem and scope

Moving the publisher from the 0.14.1 catalog to the 0.16.0 catalog exposed a gap in the adopter workflow too. A valid binding can replace the previous one while Codex has no snapshot or plugins for the new catalog. The catalog file checks pass, and the first session can start without the selected skills. The 0.16.0 qualification checked discovery after a separate refresh. On Codex CLI 0.173.0, the publisher reproduced the missing snapshot and restored discovery with the targeted native refresh.

Apply the readiness requirement to Codex migrations in both adopter lanes. Cover recognized legacy state through `migrate` and current GZ Lite state through `freshen`. The publisher uses the same readiness criteria when it changes its development binding. Its checkout does not adopt itself. Keep the existing versioned marketplace and exact release and component pins under [ADR-0001](../../decisions/ADR-0001-001-qualify-exact-component-combinations.md) and [ADR-0009](../../decisions/ADR-0009-001-ship-the-update-skill-as-a-plugin.md).

## Approaches

- Keep the existing sequence and add a fresh-session check after apply. This makes the failure visible but leaves the adopter on the new binding when the check fails.
- Prepare the selected Codex catalog, prove discovery, then apply the reviewed plan and verify again while rollback is available. This removes the separate cache-repair step on the supported path and preserves the previous binding if the new one cannot load. This is the selected approach, subject to [ADR-0011 edition 1](ADR-0011-001-verify-codex-before-accepting-a-migrated-binding.md).
- Require readiness inside Codex startup for every direct desktop or CLI open. This would cover entry points outside GZ Lite's control and requires a change in Codex. Keep it outside this migration.

## Adopter workflow

1. Preview as usual. The preview remains read-only, presents the candidate Codex catalog and exact pin, and says whether the plan changes Codex discovery. It continues to identify the files, deletions and saved copies by fingerprint.
2. Apply with the reviewed fingerprint and explicit `--prepare-native codex`. The flag authorizes preparation of the catalog already named by the plan. Reject a stale fingerprint or absent Codex binding before invoking Codex. Reject unsupported project scope before refreshing the catalog or writing adopter files. An ordinary file-only apply continues to work and reports native readiness as pending when it changes discovery.
3. Give Codex the candidate binding for this invocation only and let the named marketplace refresh resolve the exact catalog and component pins. The current project binding and legacy files remain in place. Check the cached catalog and plugin identities, and confirm that a fresh process can discover the enabled candidate skills from the pinned sources. This check may see the old skills too because the old binding and copies still exist. Record prior and observed sources separately.
4. Revalidate the reviewed plan after preparation and use the existing apply and rollback path. Before clearing the rollback copies, query fresh discovery from the project root and a nested directory using the effective project settings. Require one enabled copy of each expected skill, from the selected source. Confirm no enabled Backplane skills. Compare an outside directory before and after using fresh processes with ordinary configuration. Compare effective activation against the reviewed plan. If this check fails, use the existing rollback path and report any recovery files.
5. Emit the file result and native discovery result separately. Report other hosts, dependency/lock work and product verification as separate work when applicable. A retry can reuse a matching cache after checking its sources and discovery. After success, a repeated preview reports the same write-free result as today.

Use Codex's native CLI and discovery interface. Keep host state in Codex's own cache. Preserve project and user settings outside the reviewed plan, old cache entries and explicit disables. The command never broadens trust or activates plugins outside the project. Plain `git pull` and opening an already-running desktop client are outside this completion claim. Publisher instructions apply the same prepare and discovery checks before accepting a new tracked binding, without invoking adopter migration commands.

## Acceptance

Use invented adopters under the supported managed Python baseline. Exercise the public CLI seams through both commands. Provide deterministic host failure controls without live network dependence in the routine suite, and qualify the integration and real fresh-session discovery separately with a pinned Codex CLI in a disposable trusted profile. Check these outcomes:

- With only the previous catalog cached, the old binding stays active during target preparation. The final root and nested sessions each find the target skills once. The outside control finds no new activation. Repeat with an empty profile.
- A failed refresh, wrong resolved SHA, wrong plugin source, unsupported host or stale fingerprint leaves the previous configuration, lock and legacy skill copies intact. A scope conflict leaves user configuration untouched.
- A host failure after file writes reaches rollback. Restore the previous binding and preserve original files and edited backups. If recovery cannot finish, retain the existing actionable recovery report.
- A retry with the matching cache avoids a redundant refresh. A repeated preview after success reports no file changes. A file-only apply, disabled Backplane and unrelated customization retain their existing behavior.
- Verify the installed CLI and the publisher binding-change procedure from a disposable checkout. Record what the tested CLI supports. Keep desktop, Claude Code, OpenCode and embedded XPPython3 evidence separate.

The checkout retains the published version mirrors while this scope is a proposal. The [roadmap](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md#selected-0200-scope--codex-migration-readiness) owns the bounded scope.

## Feasibility evidence

On December 2, Codex CLI 0.173.0 used invocation-only configuration to select the already cached 0.14.1 gz-skills source in this publisher checkout while the tracked configuration continued to select 0.16.0. Fresh root and nested discovery each found the same one skill from the selected 0.14.1 cache. An earlier probe using quoted dotted override keys was ineffective. Read back the effective configuration in the qualification test. This probe establishes that cached discovery can be tested without changing the project binding. The cold-cache refresh through invocation-only settings and the complete file transaction still require qualification.
