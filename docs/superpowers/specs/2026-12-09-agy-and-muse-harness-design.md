# Antigravity and Muse harness onboarding design

Proposed backlog scope, December 9, 2026. Each CLI qualifies independently.
The starter continues to frame scope and acceptance, Superpowers owns the
development workflow, and gz-skills supplies supplemental disciplines. Project
rules and operational skills stay with the adopter. Backplane stays disabled
and deferred. GZ Lite qualifies publisher changes in disposable adopters and
never adopts itself. [Architecture](../../architecture.md) ·
[Proposed ADR-0012 edition 1](ADR-0012-001-provision-additional-harnesses-at-repository-scope.md)

## Release and support boundaries

The published baseline is `0.20.0` at
`f96c1af578ea826b1eb9cb60d5d136af9e44d00f`. Bundle, runtime, Python project,
both starter manifests and changelog agree. The next release has no selected
harness scope. A published opt-in workspace contract is additive minor work.
If selected next, `0.20.0` → `0.21.0` could include either or both Tier 1
deliverables. Each host must meet its own acceptance gate. Scope selection
and version reconciliation happen together at implementation. Any later native
lane derives its target from the published baseline at that time. Starter,
component and adopter versions remain independent.
[Published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.20.0) ·
[Version procedure](../../versioning.md#required-version-decision-procedure)

Tier 1 documents and qualifies workspace compatibility for the tested CLI and
platform. Tier 2 adds a supported `configure --host` and `localize --host`
lane, managed status and native verification, reviewed migrations, lifecycle
documentation, and release-matrix ownership. Desktop, IDE and additional CLI
platforms qualify separately. Keep both tiers opt-in. Leave new native lanes
pending when a host cannot establish repository-owned selection and activation.

## Host evidence and proposed delivery

| | Antigravity CLI (`agy`) | Muse Code (`muse`) |
| --- | --- | --- |
| Evidence | Local macOS ARM64 `1.5.27` validator and embedded discovery docs. Isolated print and ACP launches reached authentication. Effective workspace discovery is UNKNOWN. | Maintainer-provided macOS `1.4.28` (`1.4.28-R10562.1`) receipt. The checkout also reports that version. Isolated echo runs observed hierarchical workspace rules, flat skill discovery and empty account state. |
| Rules | Keep `AGENTS.md` and preserve existing `GEMINI.md`. Check root and nested activation, the 24,000-byte cap after expansion, and the 20,000-token aggregate budget for always-on and global rules. | Keep `AGENTS.md`. Deeper project rules win. A same-directory `CLAUDE.md` is a fallback and yields an ignored-file warning when `AGENTS.md` exists. Explain per-run workspace trust and observed combined truncation near 64 KiB. |
| Tier 1 | Use opt-in `.agents/skills.json` entries for direct `skills/` directories in ignored checkouts at the exact adopter-lock SHAs. A nested collection symlink cannot expose the collection. | Use one level of project-owned `.agents/skills/<name>/SKILL.md` packages. For an optional pinned stack pilot, use per-skill POSIX links to reviewed local checkouts only when the adopter checks other hosts for duplicates. Recognize skills by frontmatter name and require a description. A collection link, nested package, `.muse/skills/` or `.claude/skills/` cannot serve as the delivery route. |
| Tier 2 candidate | Prefer `.agents/plugins.json` with repository-relative staged native plugin paths. Preserve `.agents/plugins/marketplace.json` byte-for-byte. Verify namespaces, manifest path handling and project-local conflict handling. | Prefer the native project install route if the trust and storage probe proves it. Record the selected binding in the existing bundle lock. A scoped `run-muse` launcher is a fallback design for separate approval if the native route cannot meet policy. |
| Promotion gap | Some personal CLI skill directories outrank workspace skills and bypass manifest exclusions. Prove selected sources and local handling of duplicates with an isolated signed-in fixture. | No repository plugin declaration is known to auto-load. `muse plugins install --scope project` was blocked by trust even after a trusted echo run. Project-scope storage, durable trust and exact-source update behavior are UNKNOWN. |

Use the update runbook for Tier 1. For Tier 2, qualify the existing
`gzl-update` skill inside a native `gzlite` plugin. Check plugin bundles at
their actual package roots. `agy` native hooks, if needed, use root
`hooks.json`, and plugin rules live in `rules/`. Muse native hooks, if needed,
use structured argv under `capabilities.hooks` and PascalCase events. This
design adds no hooks. The exact Agent Plugins 1.0.0 `$schema` value for Muse
is UNKNOWN. Qualify the native `.muse-plugin/plugin.json` path with
`schemaVersion: 1` and review sibling-manifest warnings.
[Antigravity discovery](https://antigravity.google/docs/customization-discovery/) ·
[Antigravity plugin layout](https://antigravity.google/docs/build-plugins/) ·
[Update runbook](../../updating.md)

## Code and release seams for native promotion

- `src/gzlite/native.py`, `native_json.py`, `native_scope.py`,
  `native_identity.py`, and `cli.py` tie host paths to merge, scope, identity,
  configuration and status. Teach each dispatcher its own format and preserve
  explicit unknown-host errors. Several branches currently fall through to
  OpenCode. A host with no native file needs a binding abstraction at that
  boundary. Avoid adding a filename that the runtime ignores.
- `src/gzlite/migrate_legacy.py`, `migrate_hosts.py`, `migrate.py`, `freshen.py`,
  `drift.py`, `paths.py`, and `fingerprint.py` carry historical host lists,
  fingerprints and file transactions. Recognize managed bindings only. Keep
  legacy default Codex interpretation. Preview the candidate, verify staged
  pinned sources, recheck the fingerprint, then switch and confirm discovery
  while rollback is available. `localize` repairs activation without moving
  the adopted pin. `native_launch.py` and `codex_native.py` are precedents for
  scope control and native evidence. Keep their existing behavior intact.
- `src/gzlite/verification_artifacts.py` recognizes a fixed set of host
  files. Extend static checks where the new lane adds an artifact. Keep
  `status` deterministic and report configured, materialized and native
  readiness distinctly. Use an explicit native verification operation for
  doctor-style diagnostics. Current public equivalents of init, update and
  doctor are `configure`, `gzl-update`/`migrate`/`freshen`, and `status`/`verify`.
  The gz-skills `vendor` command has its own snapshot lock and is outside this
  adoption flow.
- `bundle.json` remains composition authority. Audit both marketplace files
  and `catalog.py` (`MARKETPLACES` and `VERSION_FILES`). Existing adapters keep
  their formats. A new native manifest extends starter version mirror checks
  in `release_check.py`, wheel resources in `tools/package_resources.py` and
  `tools/verify_distribution.py`, and `pyproject.toml` packaging rules where
  required. Update `tools/build_release_history.py`, the release-history schema
  and generated snapshots for new managed paths while preserving old entries.
  Use the existing release record, changelog, and `docs/evidence/` receipts.
- Review `README.md`, `templates/AGENTS-gzlite.MD`, `docs/adoption.md`,
  `docs/adoption-workflow.md`, `docs/updating.md`,
  `docs/migrating-from-gz-starter.md`, and `docs/structure.md` for host routing.
  Tier 2 must document separate provisioning, activation, update, rollback and
  removal. Run the locked checkout, resource/catalog and installed-artifact
  gates and affected native checks at integration or release.
  [Verification policy](../../engineering/verification-policy.md#starter-checkout-gates)

## Component and maintainer decisions

- Tier 1 uses the current exact pinned skill trees. The pinned Superpowers
  already carries both host manifests and tool mappings. Superpowers owns any
  bootstrap, hooks or workflow adaptations. Test representative workflow
  startup with the actual host, since validator and inventory results cannot
  establish agent behavior.
- For native packaging, gz-skills owns any new host manifests or releases.
  Require strict validation on the `agy` gz-skills artifact and `valid: true`
  with reviewed warnings on the Muse artifact. In `agy` strict validation at
  the current pins, Superpowers has three ignored-file warnings and GZ Lite
  and gz-skills lack a native manifest. The supplied Muse receipt found that
  GZ Lite's existing package validates through the Claude manifest with four
  warnings. A native Muse manifest must prove deliberate selection and preserve
  the Codex and Claude consumers. GZ Lite owns its own adapter and verifies
  exact component combinations under ADR-0001.
- Approve the exact proposed repository-scope ADR before dependent work.
  Select the first release scope independently. Revisit native promotion for
  each host after its isolation and effective activation evidence. Any launcher
  that establishes an alternate persistent configuration or trust boundary
  needs a separately approved decision before implementation. Keep companion
  release ownership independent and apply the existing ecosystem consistency
  check if companion policy or release work enters scope.

[Pinned Superpowers Antigravity manifest](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/.antigravity-plugin/plugin.json) ·
[Pinned Superpowers Muse manifest](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/.muse-plugin/plugin.json) ·
[Ecosystem authority](../../versioning.md#ecosystem-policy-authority-and-consistency)
