---
id: ADR-0016
title: Separate Codex activation from Git
revision: 1
state:
decision_date:
revision_date: 2026-12-13
approved_by:
approved_revision:
approval_ref:
---

# Separate Codex activation from Git — proposal, edition 1

## Scope and context

The [fast-forward replay](../../evidence/2026-12-13-codex-sync-replay.md) showed how a tracked catalog switch can strand a checkout with a working older snapshot. [ADR-0011](../../decisions/ADR-0011-001-verify-codex-before-accepting-a-migrated-binding.md) guards explicit migrations and excludes arbitrary Git updates. This proposal extends its preparation and verification rules to publisher and adopter checkouts that opt into local activation. It preserves [exact qualification](../../decisions/ADR-0001-001-qualify-exact-component-combinations.md) and [plugin delivery](../../decisions/ADR-0009-001-ship-the-update-skill-as-a-plugin.md).

## Alternatives

Recovery after a pull leaves a discovery gap. Guarding the sync command alone leaves other Git clients exposed. Separating the tracked selection from local activation covers ordinary pulls after conversion, at the cost of per-checkout setup and possible lag.

## Decision and rationale

GZ Lite owns a tracked, reviewable project selection and a separate, ignored, checkout-local Codex configuration. Git distributes intent. Only an authorized local reconciliation may change the effective binding. Keep shared project settings reviewable and preserve unrelated local settings. GZ Skills stays independent of delivery.

Prepare and verify immutable sources before switching. Recheck inputs, atomically replace the local file and verify fresh discovery before accepting the change. Restore prior state on failure when safe. Detect interruptions and concurrent edits without overwriting them. Report pending or failed activation separately from Git success. Preserve trust, user defaults, caches and other projects.

## Consequences

A fresh clone requires bootstrap. Moving an existing tracked file requires a staged migration because Git can remove it on the first pull. Do not publish a cutover until recovery is qualified. Older branches that still track the path, cache eviction, shared physical working directories and running Desktop sessions limit the guarantee. No global hooks, automatic trust or implicit plugin installation.

## Confirmation

Exercise the [design's acceptance cases](2026-12-13-codex-local-activation-design.md#acceptance) on independent checkouts and hosts. Keep the existing binding until the host proves project scope and exact discovery. Record unsupported cases explicitly.
