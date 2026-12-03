---
id: ADR-0011
title: Verify Codex before accepting a migrated binding
revision: 1
state:
decision_date:
revision_date: 2026-12-02
approved_by:
approved_revision:
approval_ref:
---

# Verify Codex before accepting a migrated binding — proposal, edition 1

## Scope and context

The publisher switched its tracked Codex configuration from the released 0.14.1 catalog to the released 0.16.0 catalog. Its older cache still contained the 0.14.1 snapshot, and the candidate snapshot was absent. Codex CLI 0.173.0 opened a fresh discovery process without the selected skills. A targeted refresh installed the configured immutable snapshot and made fresh discovery work. The [0.16.0 qualification](../../evidence/2026-12-01-0.16.0-plugin-discovery.md) had tested discovery after that kind of refresh.

[ADR-0001](../../decisions/ADR-0001-001-qualify-exact-component-combinations.md) requires exact source qualification. [ADR-0009](../../decisions/ADR-0009-001-ship-the-update-skill-as-a-plugin.md) owns plugin delivery and migration of managed copies. Both remain current. The change is to the supported Codex migration operation. Today the helper writes reviewed files and leaves native operations to a separate procedure. See the [architecture](../../architecture.md#component-ownership-and-delivery) and [migration guide](../../migrating-from-gz-starter.md).

## Alternatives

1. Keep file-only migration and report discovery afterward. This is compatible and simple. A failed check leaves the adopter on the candidate binding and requires manual recovery.
2. Let an explicitly authorized migration prepare and verify the candidate before retiring the old binding, then check actual discovery before closing file rollback. This keeps the old project files usable when the host cannot prepare the candidate. It makes the success condition enforceable by the supported operation.
3. Rely on Codex startup to synchronize the target before any session can start. A host change can cover plain desktop and CLI opens. GZ Lite cannot impose that guarantee through the present asynchronous refresh, and waiting for a host change would leave the migration gap open.

## Proposed decision and rationale

Choose alternative 2. Extend the existing fingerprint-reviewed `migrate` and `freshen` apply paths with an explicit Codex preparation option. Preview and ordinary file-only apply preserve their existing host boundary. The new option authorizes native preparation of the already reviewed target, using Codex's targeted marketplace refresh and discovery. It does not authorize changing activation choices, trust, user settings or unrelated repositories.

Treat the candidate native state as a prerequisite to writing the new binding. Verify the advertised catalog and installed plugins against the reviewed immutable pins, and prove that a fresh native process can load the candidate sources. Recheck the fingerprint before file apply. Keep the existing file rollback path available until a fresh process confirms effective discovery from the resulting project configuration. Reuse the existing rollback reporting for failed recovery. Cache entries populated during preparation may remain available, including after a file rollback. Keep existing caches and never use user-wide installation or activation as a fallback.

Apply the same readiness requirements to a publisher development binding change. Publisher qualification is a separate verification procedure and never creates an adopter record. The publisher's tracked bindings and published release catalogs retain their existing ownership. The native runtime owns its cache. GZ Lite owns the migration result and the evidence for it.

## Consequences

- A Codex-ready migration may need network access to fetch an uncached pinned source. Failure must be observable before retiring the previous binding, or must trigger the existing rollback if the failure occurs during final discovery.
- File-only clients keep their existing command behavior. A successful file result without native evidence cannot establish Codex readiness. Unsupported scope and other host readiness remain visible.
- New operational interface and acceptance requirements make this proposed minor work. The decision does not qualify a release, cover arbitrary Git updates or claim that a running desktop process reloads its inventory before a turn.
- Required qualification must establish native preparation under temporary invocation settings, exact identity checks, first-session discovery, and project-only activation on the supported Codex CLI. If those capabilities cannot be demonstrated, stop before claiming the guarded path works. Do not bypass the scope contract.

## Confirmation

Use the [migration design](2026-12-02-codex-migration-readiness-design.md) to verify the old-only and cold-cache paths, stale fingerprint, preparation failure, post-write rollback, retries and outside-scope isolation. Preserve exact reviewed bytes and record a separate explicit approval of this edition before implementing the native migration operation.
