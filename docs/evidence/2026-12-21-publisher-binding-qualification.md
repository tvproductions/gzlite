# Publisher binding qualification for GZ Lite 0.31.0 — December 21, 2026

Machine 1 of 2 for the publisher rebind. The published `v0.31.0` catalog
(`gzlite-0-31-0` at `5d28ee37ea3d1aa06ee041713977ebcc42c5c7d6`) was
qualified in disposable checkouts with isolated host profiles. The tracked
publisher bindings were **not** changed: `.codex/config.toml` still selects
`gzlite-0-20-0` and `.claude/settings.json` still selects `gzlite-0-16-0`.
Per [structure.md](../structure.md#native-development-skills) and
[ADR-0016](../decisions/ADR-0016-001-separate-codex-activation-from-git.md),
the tracked rebind waits for a second independent machine and a
coordinated cutover approval. The publisher was not converted to
checkout-local activation.
[Published release](https://github.com/tvproductions/gzlite/releases/tag/v0.31.0) ·
[Prior qualification](2026-12-09-codex-0.20.0-catalog.md) ·
[Claude project discovery](2026-12-17-claude-code-project-discovery.md)

## Codex CLI 0.179.0, macOS ARM64

Disposable clones of the `v0.31.0` and `v0.20.0` tags, an unrelated outside
Git repository, and isolated `CODEX_HOME` directories with trust entries
only for the disposable repositories. Qualification used the project's own
`gzlite.codex_native.Preparation` workflow: invocation-only overrides
first, then the candidate config applied in the disposable checkout only,
then fresh root and `src/` verification with the outside control compared
byte-for-byte in behavior.

| Profile | Result |
| --- | --- |
| Cold cache (no prior catalog) | `prepare()` and `verify()` passed; 37 skills |
| Only `gzlite-0-20-0` cached (seeded with its own bundle) | `prepare()` and `verify()` passed; 37 skills; prior snapshot retained |

All 37 skills resolve from the `gzlite-0-31-0` cache: 21 gz-skills 0.16.4,
15 Superpowers 7.1.0, and `gzlite:gzl-update` 0.31.0 — no duplicates, no
Backplane skills, outside control unchanged. Backplane stayed disabled in
both profiles.

## Claude Code 2.1.351, macOS ARM64

Disposable `v0.31.0` clone with an isolated `CLAUDE_CONFIG_DIR`; the
candidate `gzlite-0-31-0` marketplace was registered from the pinned tag
checkout, and `gzlite`, `superpowers`, and `gz-skills` were installed with
`--scope project`. `claude plugin list --json` reported project-scope,
enabled installs at exactly 0.31.0, 7.1.0, and 0.16.4. Component
inventory showed 21 gz-skills skills; the cache holds 37 `SKILL.md` files
in total. A sample (`gz-skills:gzs-router`) is byte-identical to upstream
at `c1dc0971d5d24ccf40dd98224d8a99033c8d95be`. From plain `src/` the
installs report disabled, matching the December 17 finding; the checkout
root restores them. Only the disposable clone was modified; the user
profile was not touched. Fresh model-session inventory and hosted model
behavior remain unverified, as before.

## Remaining blockers

- Second independent machine qualification (Codex and Claude) and
  maintainer approval of the coordinated cutover, including updating the
  tracked `.codex/config.toml`, `.claude/settings.json`, and the binding
  text in `docs/structure.md` in one reviewed change with rollback kept
  until discovery succeeds on the real checkout.
- Windows CLI discovery and embedded XPPython3 verification: no Windows
  host and no X-Plane installation are available on this machine, and the
  embedded interpreter is host-owned. Prerequisite is access to a Windows
  host and an X-Plane host; neither was fabricated or emulated.
- GZ Go Lite parity: the settings-verification inventory is Python-tier
  tooling that stays with GZ Lite per the Go tier's parity map; the
  `.superpowers` state exclusion has no Go counterpart to mirror.
