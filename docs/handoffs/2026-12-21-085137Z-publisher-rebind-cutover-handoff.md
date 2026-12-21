# Publisher rebind cutover — fresh handoff

## Resume here

Finish the approved publisher rebind cutover. The maintainer approved the
cutover on machine-1 qualification evidence on December 21, 2026. Codex
is switched and verified on the real checkout; Claude is installed but
its tracked declaration is in the wrong form.

First concrete action: restore `.claude/settings.json`
`extraKnownMarketplaces` to the immutable git form (name
`gzlite-0-31-0`, `source: git`, `url:
https://github.com/tvproductions/gzlite.git`, `ref:
5d28ee37ea3d1aa06ee041713977ebcc42c5c7d6`, `autoUpdate: false`).
`claude plugin marketplace add` rewrote it to a local `directory` path
(`/Users/jeff/Documents/Code/agents/gzlite`) during installation.
Then verify `claude plugin list --json` still reports the three
`gzlite-0-31-0` installs enabled at project scope, update the binding
text in `docs/structure.md` (current selection, refresh example), run
`pre-commit run --all-files`, and commit the cutover. Rollback copies of
the prior configs are local-only at
`/private/var/folders/7y/cvcpqqnj2_52yy4wl780kmqc0000gn/T/opencode/cutover-rollback/`
(`config.toml`, `settings.json`). Stop and ask before any push beyond
the handoff sync, release, or second-machine claim.
[Qualification evidence](../evidence/2026-12-21-publisher-binding-qualification.md) ·
[Binding procedure](../structure.md#native-development-skills)

Claude freshness does not drive this session: OpenCode reads
`opencode.json`, which already pins Superpowers 7.1.0
(`522986da…`) and gz-skills 0.16.4 (`c1dc0971…`), matching
`bundle.json`. This session's skills load from OpenCode's
git-gz-skills install, not from `.claude/settings.json`. The Claude
restoration above is tracked-file hygiene for Claude Code users of the
checkout, not host verification for OpenCode work.
[OpenCode pin](../../opencode.json) · [Bundle](../../bundle.json)

## State at capture

At 08:51:37 UTC on December 21, 2026, branch `main` is ahead of
`origin/main` by two unpushed commits (`98cdcea` dependency
maintenance receipt, `6ae5c79` inventory fix and qualification
record) and has two uncommitted modified files, `.codex/config.toml`
and `.claude/settings.json`, carrying the cutover. The stash is empty.
No release is pending; the published baseline remains v0.31.0 at
`5d28ee37ea3d1aa06ee041713977ebcc42c5c7d6`. The second-machine
qualification criterion was formally unmet when the maintainer
approved proceeding on machine-1 evidence.
[Published release](https://github.com/tvproductions/gzlite/releases/tag/v0.31.0)

## What was completed this session

- Dependency maintenance: all direct pins, runtimes, CI actions, and
  bundle components already matched latest stable; all three locks
  resolve maximally; OSV reported zero advisories over 90 lock pairs.
  Recorded in `98cdcea`.
  [Receipt](../evidence/2026-12-21-dependency-maintenance.md)
- Verification-inventory fix: top-level `.superpowers` tool state is
  skipped like `.git` (linked entries still rejected), with a
  regression test. `pre-commit run --all-files` passes with the stale
  146M `.superpowers` checkout (uncommitted Nov 22 work, untouched)
  still present. Recorded in `6ae5c79`.
- Machine-1 qualification of the published `gzlite-0-31-0` catalog:
  Codex cold-cache and old-catalog-only profiles, and Claude
  project-scope installs, all passed.
  [Qualification](../evidence/2026-12-21-publisher-binding-qualification.md)
- Cutover preparation on the real checkout: invocation-only Codex
  preparation passed (37 skills), then `.codex/config.toml` was
  switched to `gzlite-0-31-0` and verified with fresh root and `src/`
  discovery; the outside control was unchanged. User-level
  `~/.codex/config.toml` and `~/.claude/settings.json` hashes were
  identical before and after.
- Claude: the three `gzlite-0-31-0` plugins are installed at project
  scope at exactly 0.31.0, 7.1.0, and 0.16.4. Only the tracked
  declaration form remains to fix.

## Deferred / blockers

- Windows CLI discovery and embedded XPPython3 verification: no
  Windows host and no X-Plane installation on this machine; the
  embedded interpreter is host-owned.
- Second independent machine qualification (Codex and Claude).
- Codex Desktop picker/startup behavior remains unverified, as before.
