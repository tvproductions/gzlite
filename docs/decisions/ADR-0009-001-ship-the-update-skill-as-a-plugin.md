---
id: ADR-0009
title: Ship the gzl-update skill as a plugin in the release's own marketplace
revision: 1
state: Current
decision_date: 2026-12-01
revision_date: 2026-12-01
approved_by: "project maintainer in this conversation"
approved_revision: 1
approval_ref: "#approval-evidence"
---

# ADR-0009 edition 1 — Ship the gzl-update skill as a plugin in the release's own marketplace

**Current edition 1. Explicit architectural approval recorded December 1, 2026.**
The exact reviewed proposal and the maintainer's approval are preserved below.
ADR-0007 was allocated and later reclassified (see ADR-0008's amendment
history), so this decision takes ADR-0009.

## Scope and context

GZ Lite owns one adopter skill, `gzl-update` ([structure](../structure.md)).
Today `configure`, `migrate` and `freshen` copy it into every adopter, at
`.claude/skills/gzl-update/SKILL.md` for Claude or
`.agents/skills/gzl-update/SKILL.md` for Codex and OpenCode. The copy is
managed content: the helper fingerprints it, refuses differing bytes, saves
edited copies under `.gzlite/migrated/` and picks surfaces through
`update_skill_placement` so that no host discovers two copies.

Each release already publishes a versioned marketplace (`gzlite-0-15-0`) in
both native catalogs, and adopters already pin it to the release's full SHA
and trust it. That marketplace lists Superpowers, Backplane and gz-skills, but
not gzlite's own skill. On December 1, 2026 the maintainer, reviewing the
gz-mindload adoption, said gzlite "should be installed as a plugin".

Observed cost of the copy in that adoption: the skill arrives through a third
channel beside the marketplace and the git-sourced Python dependency; renames
(`update-gz-template` → `gzl-update`) and surface moves need migration logic;
and every upgrade must reconcile one more managed file.

This decision covers only the agent-facing skill. The verification CLI stays a
locked development dependency under
[ADR-0003](ADR-0003-001-own-bootstrap-verification-in-the-starter.md);
CI and pre-commit do not load plugins. Publishing that package to PyPI is a
separate decision. Component ownership under
[ADR-0001](ADR-0001-001-qualify-exact-component-combinations.md)
is unchanged: the new plugin is gzlite's own, not an upstream component.

## Alternatives

1. **Keep copying the skill (status quo).** Works on every host, including a
   plain OpenCode launch. Keeps the third delivery channel, the placement and
   duplicate logic, and the managed-file reconciliation on every upgrade.
2. **Add a `gzlite` plugin to the release's own marketplace (proposed).** The
   plugin lives in this repository at the same commit as the catalog, so a
   relative source needs no self-referential SHA. Adopters enable
   `gzlite@gzlite-<version>` beside the other components. No copy is written.
3. **Publish a separate `gzlite-plugin` repository.** Adds a second pin that can
   drift from the release and a second trust decision. Rejected.
4. **Alternative 2 plus an OpenCode adapter.** A `package.json` and
   `adapters/opencode/gzlite.js` would let a plain `opencode` launch load the
   skill from a pinned Git source. Adds JavaScript to a Python-only starter and
   a fourth version mirror for one skill. Deferred; revisit if plain OpenCode
   launches become a supported entry.
5. **List the skill in the gz-skills marketplace.** Mixes ownership: gz-skills
   is upstream and code-free (ADR-0008), and gzl-update is starter-owned.
   Rejected.

## Proposed decision

Choose alternative 2.

- **Plugin tree.** Add `plugins/gzlite/` with `.claude-plugin/plugin.json`,
  `.codex-plugin/plugin.json` and `skills/gzl-update/SKILL.md`. That SKILL.md
  becomes the one canonical source, replacing
  `templates/skills/gzl-update/SKILL.md`. The repository's own
  `.agents/skills/gzl-update` development link is repointed to it. The plugin
  manifests' `version` mirrors `bundle.json` `template_version` and joins the
  release-integrity mirror check.
- **Catalogs.** Both catalogs list `gzlite` first, with a source relative to the
  marketplace root (`./plugins/gzlite`), enabled by default. `bundle.json`
  records it as the starter's own plugin, distinct from the three upstream
  components.
- **Configure.** Writes the `gzlite@gzlite-<version>` activation with the other
  components and stops writing a skill copy. `update_skill_placement` and the
  copy-specific drift checks are removed for hosts that install plugins.
- **Migrate and freshen.** Remove an unedited earlier copy (any recorded name or
  surface) in the same reviewed fingerprint that enables the plugin. Save an
  edited copy under `.gzlite/migrated/` and list it in the preview, as the
  existing drift rule does. Refuse when a copy remains on a surface the plugin
  host also reads, so no host discovers two `gzl-update` skills.
- **OpenCode.** OpenCode has no marketplace. It loads plugins from pinned Git
  sources in `opencode.json` through a JavaScript adapter, as gz-skills does;
  gzlite has no adapter and this decision adds none. Instead the wheel carries
  the plugin tree as a resource, and `gzlite run-opencode` adds the installed
  wheel's `plugins/gzlite/skills` directory to OpenCode's skills setting, as it
  already adds project skill directories. The adopter's locked gzlite is the
  pinned release, so the skill matches the catalog without another pin. A plain
  `opencode` launch does not see the skill; the adopter instructions already
  name the scoped launcher.

## Consequences

- One channel delivers all agent skills for Claude and Codex, under one pin and
  one trust decision. Upgrades move the skill with the marketplace ref.
- The skill appears to Claude as `gzlite:gzl-update`. Instructions that name
  `gzl-update` still route to it.
- Adopters cannot edit the skill in place. A local adaptation becomes a
  project-owned skill under a different name, reviewed like any project skill.
- Release history and `build_release_history.py` keep reading historical copy
  destinations so that `migrate` and `freshen` still recognize older adopters.
- A plain OpenCode launch loses the skill. This is a regression for that path,
  accepted because the scoped launcher is already the documented entry.
- Minor release. Plugin IDs already change once per upgrade (0.13.0), so the
  new `gzlite@` activation adds no new class of churn.

## Material uncertainty

- **Codex relative plugin source.** Claude Code accepts a source relative to a
  Git marketplace root. Codex support for a relative path inside a Git
  marketplace is unverified. If it fails, the Codex catalog falls back to a
  `url` source pinned to the release tag, verified by the existing tag-peel
  check, and that pin is set in the release commit's successor, as the
  development binding already does.
- **Native installation.** Earlier receipts show configuration alone does not
  prove installation; gz-mindload has `superpowers@gzlite-0-15-0` enabled but
  not installed. Confirmation must check installed revisions per host.

## Confirmation

- Tests through the public CLI: configure writes the activation and no copy;
  migrate and freshen remove unedited copies, save edited copies, and refuse
  duplicate discovery; the catalogs and plugin manifests agree with
  `bundle.json`.
- Installed-wheel check that the resources carry the plugin tree.
- Fresh-session discovery on Claude Code and Codex CLI in a disposable adopter,
  and through `gzlite run-opencode`, recorded as host evidence separate from the
  tests.

## Approval evidence

Source is the project maintainer conversation on December 1, 2026, held from
the gz-mindload adopter checkout. The agent presented the draft edition 1 and
asked whether the maintainer approved ADR-0009 edition 1 as written or wanted
changes first. The maintainer replied verbatim:

> approved as written

This is an agent transcription. The conversation has no durable review URL.
The [reviewed proposal](approvals/ADR-0009-001-reviewed.txt) preserves the exact
edition 1 bytes with SHA-256
`3ed323d524b9b8c9bd4a380d617acacce5fbdc7530009c3667850598a07c1068`.
The hash identifies the text; the maintainer's reply records approval.

## Administrative capture

On December 1 the draft moved from `docs/superpowers/specs/` to this file, its
state and approval fields were filled, the status line replaced the draft
notice, the relative links were adjusted to the new location, and this
evidence was added. The choice, scope, alternatives,
consequences and uncertainty are unchanged from the reviewed proposal.

## Amendment history

- Edition 1, 2026-12-01: proposed and approved by the maintainer the same day;
  exact bytes are in the reviewed proposal above.
