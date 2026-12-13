---
id: ADR-0016
title: Separate Codex activation from Git
revision: 1
state: Current
decision_date: 2026-12-13
revision_date: 2026-12-13
approved_by: Jeffry Babb
approved_revision: 1
approval_ref: "#approval-evidence"
---

# Separate Codex activation from Git — edition 1

## Scope and context

The [fast-forward replay](../evidence/2026-12-13-codex-sync-replay.md) showed how a tracked catalog switch can strand a checkout with a working older snapshot. [ADR-0011](ADR-0011-001-verify-codex-before-accepting-a-migrated-binding.md) guards explicit migrations and excludes arbitrary Git updates. This proposal extends its preparation and verification rules to publisher and adopter checkouts that opt into local activation. It preserves [exact qualification](ADR-0001-001-qualify-exact-component-combinations.md) and [plugin delivery](ADR-0009-001-ship-the-update-skill-as-a-plugin.md).

## Alternatives

Recovery after a pull leaves a discovery gap. Guarding the sync command alone leaves other Git clients exposed. Separating the tracked selection from local activation covers ordinary pulls after conversion, at the cost of per-checkout setup and possible lag.

## Decision and rationale

GZ Lite owns a tracked, reviewable project selection and a separate, ignored, checkout-local Codex configuration. Git distributes intent. Only an authorized local reconciliation may change the effective binding. Keep shared project settings reviewable and preserve unrelated local settings. GZ Skills stays independent of delivery.

Prepare and verify immutable sources before switching. Recheck inputs, atomically replace the local file and verify fresh discovery before accepting the change. Restore prior state on failure when safe. Detect interruptions and concurrent edits without overwriting them. Report pending or failed activation separately from Git success. Preserve trust, user defaults, caches and other projects.

## Consequences

A fresh clone requires bootstrap. Moving an existing tracked file requires a staged migration because Git can remove it on the first pull. Do not publish a cutover until recovery is qualified. Older branches that still track the path, cache eviction, shared physical working directories and running Desktop sessions limit the guarantee. No global hooks, automatic trust or implicit plugin installation.

## Confirmation

Exercise the [design's acceptance cases](../superpowers/specs/2026-12-13-codex-local-activation-design.md#acceptance) on independent checkouts and hosts. Keep the existing binding until the host proves project scope and exact discovery. Record unsupported cases explicitly.

## Approval evidence

Agent transcription from the GZ Lite voice session on December 13, 2026.
After the design walkthrough, the assistant requested separate confirmation
of ADR-0016 edition 1 as written. Jeffry Babb replied:

> I approve ADR 0016 edition 1 as written.

The [reviewed proposal](https://github.com/tvproductions/gzlite/blob/b7ccb6d5564cf0e6f085f1dc01a20add5d5cf1f2/docs/superpowers/specs/ADR-0016-001-separate-codex-activation-from-git.md)
is preserved in Git at commit `b7ccb6d5564cf0e6f085f1dc01a20add5d5cf1f2`,
SHA-256 `9d0d2aaace18fb145199aeff2ef08cc0e8f5ff0f4a2a6d5b2eaee33c3bcf5082`.
Administrative capture moved the file to the decisions collection, filled
approval metadata, updated the heading and relative links, and appended
this evidence. The approved choice and constraints are unchanged.
