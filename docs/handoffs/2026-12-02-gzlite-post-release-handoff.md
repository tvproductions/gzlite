# GZ Lite 0.16.0 post-release handoff

## Resume here

The 0.16.0 release and publisher binding are complete. Start in the
`gzlite` publisher checkout. Run `git fetch origin main --tags`, compare
`HEAD` with `origin/main`, and check CI for that exact commit. Confirm
`v0.16.0` still peels to `887d5363f44fbb33043138f9a5c347e6b5829705`.
If the branch has advanced, review its changes before using this checkpoint.

For an authorized adopter rollout, start in the adopter checkout, read its
instructions, and identify its recorded template before selecting a command.
Use `migrate` for a recognized legacy lock, `freshen` for an existing GZ Lite
lock, or `configure` for first adoption. For an upgrade, inspect the preview
and stop at the fingerprint approval boundary before applying it. Verify
managed status, exact project-scoped installations and discovery in a fresh
session. [Migration and upgrade procedure](../migrating-from-gz-starter.md) ·
[Native installation](../adoption.md#repository-owned-installation-and-brownfield-repair)

## Verified checkpoint

- Published 0.15.0 → 0.16.0 (minor) under ADR-0009. The GitHub release and
  annotated tag identify `887d5363f44fbb33043138f9a5c347e6b5829705`.
  The bundle, package, both catalog names and both plugin manifests mirror
  0.16.0. [Release](https://github.com/tvproductions/gzlite/releases/tag/v0.16.0) ·
  [Release evidence](../evidence/2026-12-02-0.16.0-release.md) ·
  [Governing decision](../decisions/ADR-0009-001-ship-the-update-skill-as-a-plugin.md)
- Before this handoff, clean local `main` and `origin/main` matched at
  `377a34aaffe056f53c4e48287764ef1d25ba1c6d`. This follow-up pins the
  publisher's Claude and Codex settings to the released catalog, retires both
  development skill links, and aligns the OpenCode upstream pins.
  [Binding CI](https://github.com/tvproductions/gzlite/actions/runs/46821601932)
- The release gate passed with 405 unittest cases and two skips. Fresh
  disposable Claude and Codex sessions found one `gzlite:gzl-update` inside
  and zero outside. OpenCode 2.4.3 discovered the skill from the released wheel.
  A disposable Claude adopter moved from the published 0.15.0 SHA to the
  published 0.16.0 SHA, removed its untouched skill copy, enabled the plugin,
  and reported `current` with zero writes or deletes on repeat.
  [Release CI](https://github.com/tvproductions/gzlite/actions/runs/46820188953)
- December 2's bounded check matched the selected uv, ty, setup-uv,
  Superpowers, gz-skills and Backplane releases. The December 1 preflight
  remains the dated source for both lock inventories and their audits.
  [Publisher preflight](../evidence/2026-12-01-0.16.0-preparation.md)

## Remaining scope

- The real `gz-mindload` adopter was last observed on 0.15.0. Its 0.16.0
  upgrade and fresh-session checks have their own approval and evidence.
  [Prior adopter observations](2026-12-01-gzlite-0.16.0-plugin-delivery-handoff.md#evidence-from-gz-mindload)
- Ordinary-profile and desktop discovery, model invocation, the combined
  OpenCode stack, OpenCode 2.2.0, and embedded XPPython3 remain unverified.
  Backplane stays disabled. Cognitive measurement is **DEFERRED / UNKNOWN**,
  ceiling 15. Retained analyzer findings are in the preflight receipt.
- The strict-hexagonal follow-up has a provisional 0.17.0 target. Lite records
  await explicit approval of ADR-0005 edition 3. The Go tier has its own
  scope and handoff. The 0.16.0 tracking issue still requires authorization.
  [Roadmap](../../ROADMAP.md#lite-management-records-and-follow-through) ·
  [Proposed ADR edition](../superpowers/specs/ADR-0005-003-own-lite-management-records-in-the-starter.md) ·
  [Go tier handoff](2026-11-28-gzglite-design-continuation.md)
