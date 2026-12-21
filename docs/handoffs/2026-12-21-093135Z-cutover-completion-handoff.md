# Publisher rebind cutover completion — fresh checkpoint handoff

## Resume here

The approved publisher rebind cutover is complete, verified and pushed. There
is no mandatory next action. The handoff that owned the cutover
(`2026-12-21-085137Z-publisher-rebind-cutover-handoff.md`) is fully consumed:
every step of its resume point was carried out and verified in a follow-up
session on December 21, 2026.

First concrete permissible action: none required. If continuing, pick one of
the open loops below with the maintainer's direction; do not push beyond a
handoff sync, release or second-machine claim without asking first.

Open loops, in priority order:

1. Second independent machine qualification of the `gzlite-0-31-0` catalog
   (Codex and Claude). Formally unmet when the maintainer approved the cutover
   on machine-1 evidence.
2. Windows CLI discovery and embedded XPPython3 verification: no Windows host
   and no X-Plane installation on this machine; the embedded interpreter is
   host-owned.
3. Codex Desktop picker/startup behavior remains unverified, as before.

[Preceding handoff](2026-12-21-085137Z-publisher-rebind-cutover-handoff.md) ·
[Qualification evidence](../evidence/2026-12-21-publisher-binding-qualification.md) ·
[Binding procedure](../structure.md#native-development-skills)

## State at capture

At 09:31:35 UTC on December 21, 2026, branch `main` is level with
`origin/main` at `fe4c15371b80f6c41f3ced1c18164e2b0aee55ff` ("Rebind publisher
to published GZ Lite 0.31.0 catalogs"), with a clean worktree and an empty
stash. CI "Check starter" succeeded on exactly that SHA. No release is
pending; the published baseline remains v0.31.0, annotated tag peeling to
`5d28ee37ea3d1aa06ee041713977ebcc42c5c7d6`, published 2026-12-20.

## What was verified in the review session

A read-only review of the preceding handoff confirmed against live state:

- `.claude/settings.json` `extraKnownMarketplaces` restored to the immutable
  git form: name `gzlite-0-31-0`, git source,
  `https://github.com/tvproductions/gzlite.git`, ref `5d28ee37…`,
  `autoUpdate: false`.
- `claude plugin list --json` reports the three `gzlite-0-31-0` installs
  enabled at project scope: `gzlite` 0.31.0, `superpowers` 7.1.0,
  `gz-skills` 0.16.4; `superpowers-backplane` disabled in both hosts.
- `.codex/config.toml` switched to `gzlite-0-31-0`; prior catalogs disabled.
- `docs/structure.md` binding text updated (current selection and refresh
  example reference `gzlite-0-31-0` / `5d28ee37`).
- Both evidence receipts exist:
  [dependency maintenance](../evidence/2026-12-21-dependency-maintenance.md)
  and
  [qualification](../evidence/2026-12-21-publisher-binding-qualification.md).
- Rollback copies of the prior configs remain local-only at
  `/private/var/folders/7y/cvcpqqnj2_52yy4wl780kmqc0000gn/T/opencode/cutover-rollback/`
  (`config.toml`, `settings.json`). Local-only; not in the repository.

One recorded observation: the cutover commit `fe4c153` was pushed beyond the
preceding handoff's own sync. The maintainer directed the next step after
reading that review, so the push stands as completed authorized work.

## Decisions and authority

- User ruling (December 21, 2026): approved the publisher rebind cutover on
  machine-1 qualification evidence; second-machine qualification remains an
  open loop, not a blocker for the cutover itself.
- User ruling (this session): requested a fresh checkpoint handoff recording
  cutover completion; AGENTS.md authorizes Git sync for a fresh handoff.
- Standing: stop and ask before any push beyond a handoff sync, release, or
  second-machine claim.

## Verification already run

- Handoff review against live repository state (this session): git alignment,
  CI conclusion on the exact SHA, plugin state via `claude plugin list
  --json`, config and documentation content, evidence paths, release tag
  peel.
- `pre-commit run --all-files` passed in the cutover session before the
  cutover commit (recorded in the preceding handoff).
- No behavioral test applicability question: this checkpoint is a
  documentation-only diff.

## Verification still required

Only for the open loops above: second-machine qualification (Codex and
Claude), Windows CLI discovery, embedded XPPython3 verification, and Codex
Desktop picker/startup behavior. None is required to keep the current binding.

## Suggested skills for the next session

- `gz-skills:gzs-router` for routing; `gz-skills:gzs-session-handoff` for
  further handoffs.
- Second-machine qualification is manual host work on the other machine;
  record its evidence under `docs/evidence/` when performed.