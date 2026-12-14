# Adopter update verification implementation plan

Use Superpowers executing-plans for this change.

**Goal** Make the result of a repository update and the result of native skill
discovery explicit during each adopter rollout.

**Architecture** `gzlite freshen` continues to inspect repository files. The
update skill uses the existing host procedures and reports their actual results.
The maintainer approved this bounded correction for the [0.18.1 scope](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md#selected-0181-scope--adopter-update-verification).

**Tech stack** Managed CPython 3.14.10, locked uv, unittest, packaged skill text.

- [x] Extend the public `freshen` regression to require a native follow-up on
  both a changed plan and a write-free `current` result. Show the existing
  `current` branch fails. Keep its status, fingerprint and write semantics.
- [x] Clarify the CLI result. Complete the `gzl-update` native verification step
  and document the Codex refresh through the existing host guide. Verify the
  cold-profile scenario and an already verified host scenario.
- [x] Regenerate wheel resources and verify parity. Run the full checkout and
  installed-artifact gates. Reconcile the changelog and roadmap with the results.

## Verification

The public CLI test failed on the original output and passed with all 52
freshen tests. A write-free preview against Framewright's exact published
`0.18.0` ref returned `current`, no fingerprint, and the native follow-up.
The skill review exercised an unavailable Codex marketplace and a host with
passing discovery evidence. The former stayed pending and the latter could
close the rollout.

All four checkout hooks, catalog validation, packaged resource parity, and
isolated source distribution and wheel checks passed. The wheel's skill bytes
matched the plugin source. All three hosted jobs passed for the exact 0.18.1
tagged commit, and the published-release guard returned zero findings.
[Release preflight](../../evidence/2026-12-02-0.18.1-preparation.md) ·
[Exact-commit CI](https://github.com/tvproductions/gzlite/actions/runs/47035254649) ·
[Published release](https://github.com/tvproductions/gzlite/releases/tag/v0.18.1)
