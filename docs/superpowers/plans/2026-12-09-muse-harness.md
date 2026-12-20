# Muse Code harness onboarding plan

> Use `superpowers:executing-plans` for the selected documentation work.
> Native promotion has its own evidence gate.

**Goal.** Qualify workspace compatibility in Muse Code and establish a
repository-scope contract before promoting it to a supported harness.

**Architecture.** Muse reads the adopter's existing `AGENTS.md` and flat
workspace skill directories. For native promotion, the existing bundle lock
owns exact revisions and a verified native project binding owns activation.

**Tech stack.** Muse Code CLI, offline echo provider and JSONL traces, Git,
isolated HOME and XDG directories, locked uv and unittest.

**Spec.** [Shared harness design](../specs/2026-12-09-agy-and-muse-harness-design.md) ·
[Approved ADR-0012 edition 1](../../decisions/ADR-0012-001-provision-additional-harnesses-at-repository-scope.md)

## Selected documentation work

The maintainer selected the opt-in Muse workspace guide for the **0.31.0
minor** after the 0.30.0 publisher handoff. The published baseline is
[v0.30.0](https://github.com/tvproductions/gzlite/releases/tag/v0.30.0) at
`fc7e640269ba9444f4c1b262b288af8024fb44e1`. The shared design treats a first
published workspace contract as additive minor work. This scope covers
project-owned rules and flat skills on the qualified Muse Code 1.4.28 macOS
ARM64 workspace path. Existing adopters can use it alongside their current
host configuration. [Workspace qualification](../../evidence/2026-12-20-muse-workspace.md)

The 36 mixed-host duplicate names defer optional pinned workflow links.
Native installation, model-driven invocation, additional platforms, Windows
and embedded XPPython3 qualification, and Backplane remain deferred.
Acceptance requires the guide's trusted root, nested workspace, untrusted
and outside controls to agree with the CLI evidence, all entry links to reach
the guide, and matching source and packaged adopter instructions. The full
publisher checkout and exact-commit hosted gates apply at release acceptance.
Version mirrors and the changelog advance in the separately authorized
release commit.

The Go parity review covered GZ Go Lite at
`58a856692ffc11a9d6198a95f86486ba7ff3e68d`. The guide describes the Muse
workspace interface, which an adopter can use independently of its language
tier. The Go counterpart is still planning its adopter and discovery
contracts. The Muse guide introduces no GZ Lite CLI inputs, managed state,
or activation behavior to carry over. Revisit the evidence when the Go
counterpart selects its host coverage.
[Go parity guide](https://github.com/tvproductions/gzglite/blob/58a856692ffc11a9d6198a95f86486ba7ff3e68d/docs/feature-parity.md)

The [roadmap and changelog guidance correction](2026-12-14-gzlite-roadmap-changelog-review.md#december-20-adopter-guidance-correction)
is a compatible documentation fix in the pending 0.31.0 scope. Verify its
adopter instruction and template delivery alongside the selected Muse guidance.

## Tier 1 — workspace compatibility

Estimate **half a day to two engineering days** and a targeted documentation
and receipt review per affected release. Author four guidance edits, a receipt
and the generated fragment mirror. Share the navigation edits with the `agy`
pilot if both are selected. Use existing workspace surfaces.

- [x] Add a Muse CLI workspace subsection in `docs/adoption.md`, with links
  from `docs/adoption-workflow.md`, `README.md`, and
  `templates/AGENTS-gzlite.MD`. Explain per-run trust for a reviewed workspace,
  deeper `AGENTS.md` precedence, same-directory `CLAUDE.md` fallback and the
  observed combined rules cap around 64 KiB. Describe flat
  `.agents/skills/<name>/SKILL.md` packages and required frontmatter name and
  description. Keep the CLI host list and default generated files unchanged.
- [x] Qualify root, nested, untrusted and outside Git workspaces on Muse Code
  `1.4.28` using `muse exec --provider echo --trust-workspace --json` inside
  an isolated HOME, XDG config and data profile. Omit the trust flag for the
  negative control. Use an invented `--prompt-file` and collect the terminal
  event and rule sentinels from session evidence. If the probe needs a
  session log, keep it within the disposable profile and publish only the
  relevant result. Use `muse skills list --source project` and
  `muse skills validate <directory> --json` for discovery and validation.
  Include root/nested rule precedence, a same-directory `CLAUDE.md`, a bad
  skill missing its description, and an ignored nested collection.
- [ ] Deferred pinned workflow pilot. If later qualified for shared workspaces,
  stage Superpowers and gz-skills at the adopter-lock Git origin and exact
  SHA in `.gzlite/native/muse/<component>/<full-sha>/`. With explicit adopter
  review, use one relative symlink per skill directly under `.agents/skills/`
  on a qualified POSIX filesystem. Check names from frontmatter, target
  containment and exact sources. Decline an overwrite or competing source.
  Verify both Muse and any existing supported host which scans the shared
  directory. Removal covers only the links introduced for this pilot, and
  rollback restores the earlier verified targets. Document the scope limit
  when the host or filesystem cannot pass these checks.
- [x] Validate `plugins/gzlite` with `muse plugins validate <directory> --json`
  and retain the observed selected manifest and four warnings in the receipt.
  Route adopter updates through the runbook. Verify `run.terminal.completed`,
  actual rule and inventory evidence, an outside control, and preserved user
  state. Echo verifies context assembly and discovery and gives no evidence
  of model-driven workflow execution. [Qualification and guide replay](../../evidence/2026-12-20-muse-workspace.md)
- [x] Regenerate with `uv run --locked python tools/package_resources.py`,
  check `uv run --locked python tools/package_resources.py --check` and
  `uv run --locked gzlite validate`.
- [x] Run the full checkout gates, refresh release-time maintenance evidence,
  reconcile the 0.31.0 version mirrors, and verify exact-commit hosted CI
  during the separately authorized release procedure.

### Documentation verification

The guide navigation and fragment reference resolved to the workspace
section. The focused hook selection passed all nine tests. `uv build
--no-sources` produced a source archive with the guide and navigation files
and a wheel with the matching adopter fragment. In an isolated installation
constrained by the publisher lock, all three supported host configurations
delivered the Muse guide pointer for new and existing invented adopters.
Existing `AGENTS.md` bytes were preserved, and configuration created no
project skill package. `gzlite release check --published` returned zero
findings for the 0.30.0 baseline.
[Muse CLI evidence](../../evidence/2026-12-20-muse-workspace.md#documentation-command-replay)

### Scoped gz-skills maintenance

The maintainer selected the stable gz-skills update for this release scope.
The bundle advances from v0.16.3 at
`d61f9805e63b261508f5507802e07bb3b18d658b` to v0.16.4 at
`c1dc0971d5d24ccf40dd98224d8a99033c8d95be`. Both native catalogs, the
publisher OpenCode source, and the wheel resources use the new commit.
The upstream patch stops project setup when the root contains a dangling
`.gzkit` link. The compatibility review leaves **0.31.0** as the selected
minor. The 0.30.0 release identity and tagged catalogs remain the published
baseline. [Upstream release](https://github.com/tvproductions/gz-skills/releases/tag/v0.16.4)

The upstream annotated tag, three plugin/package manifests, and skill catalog
validated. The two upstream OpenCode adapter tests passed on Node 24.24.0.
All 58 focused publisher tests passed on managed CPython 3.14.11 with
uv 0.13.9. `gzlite validate`, the resource parity check, and the
release-integrity check passed. An isolated wheel installation delivered
the exact new lock pin through `configure` for Codex, Claude Code, and
OpenCode. All three previews left the invented adopters empty.

OpenCode 2.2.0 on macOS ARM64 loaded each enabled component once at the
exact pin using isolated profiles and the scoped launcher from the root and
`src/`. The inventory showed `gzl-update`, `using-superpowers`, and the
dependency-maintenance entry skill. The nested `skill.list` client returned
ten partial replies before the complete inventory. An unrelated Git
workspace showed zero candidate plugins and entry skills. Project rules and
project and temporary user configuration matched their original bytes. Codex
and Claude Code native rebinding and discovery follow the separate publisher
qualification procedure.
[Publisher binding procedure](../../structure.md#native-development-skills)

### Draft release notes

- **Added** opt-in Muse Code 1.4.28 workspace guidance for macOS ARM64 and a
  roadmap template with Now, Next, Later, and explicit deferrals.
- **Changed** adopter guidance for greenfield, first-time brownfield, and
  existing projects. Link selected outcomes to release scope and preserve
  published history during record cleanup.
- **Changed** reviewed update history to include the exact published v0.30.0
  snapshot. Current adopters review the target pin and project-owned records
  through the [template update procedure](../../updating.md#canonical-sequence).
- **Fixed** setup behavior for dangling `.gzkit` links through gz-skills
  v0.16.4. Its exact revision is in the bundle and both catalogs.

The Muse workspace evidence covers discovery on the tested platform.
Native Muse activation, model-driven invocation, additional host/platform
qualification, embedded XPPython3 and Backplane remain deferred.

### Local release preparation

Verified the published v0.30.0 tag and GitHub release against the baseline
commit above. The regenerated history matches the 47-release archive
through that tag. The preparatory commit retains the 0.30.0 version mirrors
and passed the normal hooks, bundle and resource checks, and local Markdown
link review. The qualified cognitive scorer passed all 42 qualification cases,
then measured 1,619 functions with a maximum of 15 and zero violations. Ruff
C901 passed, and the standalone X-Plane baseline passed on managed 3.12.16.

### Publication

GitHub published v0.31.0 at 21:11:15 UTC on December 20, 2026. The annotated
tag peels to `5d28ee37ea3d1aa06ee041713977ebcc42c5c7d6`, which the release
record names as its target. The bundle, package, both plugin manifests,
catalog names, lock, and runtime output agree on 0.31.0. The full local
unittest hook passed after the build finished, and the installed package
checks passed for the wheel and source archive. The hosted gate,
release-integrity and standalone X-Plane jobs passed for the tagged commit.
The published-release integrity check returned zero findings.
[Published release](https://github.com/tvproductions/gzlite/releases/tag/v0.31.0) ·
[Exact-release CI](https://github.com/tvproductions/gzlite/actions/runs/50680106442)

The shipped Muse workspace milestone is archived in the tagged roadmap.
Current adopters use the published exact release for a fresh review and
apply under project authority.
[Tagged roadmap](https://github.com/tvproductions/gzlite/blob/v0.31.0/ROADMAP.md#qualify-muse-code-workspace-compatibility) ·
[Roadmap rollout by adoption path](../../adoption-workflow.md#prepare-or-repair-the-project-roadmap)

## Tier 2 — promotion and implementation boundary

Estimate **2–4 engineering weeks** after trust and storage behavior is
resolved, plus **1–2 days per affected release**. Native project install and
the Agent Plugins schema literal are currently UNKNOWN. A successful validator
or a user-global marketplace pinned to `#<full-SHA>` cannot establish scope.

- [ ] Establish the supported project trust mechanism with `muse plugins
  install <path> --scope project` in an isolated profile. Determine which
  files the CLI writes and whether a different CLI process can discover the
  exact selected source from root and nested CWDs. Use two repositories at
  different pins, an outside control, an inherited duplicate, a failed update,
  a reopen, and project-only removal. Per-run `--trust-workspace` has not
  unlocked this plugin command. Preserve any existing trust and user state.
  If native scope fails, review a separate `run-muse` launcher decision
  around a repository-specific config/data profile, credential isolation and
  explicit entry point. Keep native promotion pending until one route passes.
- [ ] Design an explicit Muse binding in `.gzlite/bundle.lock.json`, retaining
  the existing starter/component SHAs as the provenance authority. A managed
  binding records project selection and activation using the proven native
  route. This design adds no fictitious auto-read Muse file. Add
  `src/gzlite/muse_native.py` for verified operations and adapt the shared
  dispatch, artifact, history and lifecycle seams mapped in the design.
  `localize` reports an unsupported scope when it cannot repair locally.
  `status` distinguishes configured, materialized and effective state.
  An explicit native check supplies doctor-style evidence. Add `run-muse`
  with a dedicated launcher only if its alternative is approved.
- [ ] Add `plugins/gzlite/.muse-plugin/plugin.json` with the qualified native
  schema version and the canonical update skill. Use the plugin subdirectory
  for validation and test intended native selection in a multi-manifest tree.
  Qualify the exact Superpowers and gz-skills artifacts with their owners.
  Mirror the new starter manifest in package resources and release version
  checks. Keep both existing marketplace files independent of Muse and use
  the local artifact path for project delivery. Add neither a global
  marketplace registration nor an extra pin authority.
- [ ] Extend the managed command tests in `tests/test_native_hosts.py`,
  `test_native_scope.py`, `test_native_identity.py`, `test_migrate.py`,
  `test_freshen.py`, `test_history.py`, `test_adr_policy.py`,
  `test_verification.py`, `test_catalog.py`, `test_release_check.py`, and
  `test_path_contract.py` where affected. Add `tests/test_muse_native.py`
  for blocked trust, wrong pins, duplicate precedence, missing runtime and
  migration rollback. Extend `test_native_launch.py` only for a selected
  launcher. Run `uv run --locked python -m unittest discover -s tests -p
  'test_native*.py'` and the full checkout and installed-artifact gates.
- [ ] Document project installation, enablement, version updates, rollback
  and removal in the adoption and migration runbooks. Record an isolated
  real-CLI receipt with exact versions, actual source paths, repo-local state
  evidence, root/nested/outside controls, fresh update and removal, and
  representative `gzl-update`, Superpowers and gz-skills invocation for each
  claimed platform. Keep model-dependent behavior explicitly pending until
  an independently authorized test can verify it.
