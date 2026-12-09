---
id: ADR-0012
title: Provision additional harnesses at repository scope
revision: 1
state:
decision_date:
revision_date: 2026-12-09
approved_by:
approved_revision:
approval_ref:
---

# Provision additional harnesses at repository scope — proposal, edition 1

## Scope and context

Google Antigravity CLI and Muse Code discover project instructions and
skills, but their native managers do not yet have equivalent, demonstrated
repository-scoped pinning in GZ Lite. `agy` can reference local workspace
paths, and some personal CLI skill directories outrank workspace entries.
Muse exposes a project install option, but its trust gate blocked the observed
attempt. Repository-owned activation is an existing requirement. ADR-0001
requires exact component qualification, ADR-0009 governs `gzl-update` plugin
delivery, and ADR-0011 supplies the guarded migration precedent for Codex.
[Adoption scope](../../adoption.md#repository-owned-installation-and-brownfield-repair) ·
[ADR-0001](../../decisions/ADR-0001-001-qualify-exact-component-combinations.md) ·
[ADR-0009](../../decisions/ADR-0009-001-ship-the-update-skill-as-a-plugin.md) ·
[ADR-0011](../../decisions/ADR-0011-001-verify-codex-before-accepting-a-migrated-binding.md)

## Alternatives

1. Qualify workspace discovery first with host-specific, repository-local
   paths and existing bundle pins. This yields testable compatibility without
   waiting for a native lifecycle or companion releases.
2. Start with native plugins for both hosts. This gives a consistent adopter
   lifecycle after materialization, trust, duplicate handling and rollback
   are demonstrated. The prerequisite evidence is presently incomplete.
3. Delegate installation to global registration or preserve the current three
   hosts. Global registration would make adopter activation depend on personal
   defaults and violates current scope policy. Retaining three hosts avoids
   ongoing qualification costs and leaves the two workspace paths undocumented.

## Proposed decision and rationale

Select alternative 1. The adopter's existing `.gzlite/bundle.lock.json` is the
authority for immutable source revisions. Review exact sources into ignored,
repository-local directories. Treat materialization and activation as separate
operations. Use `.agents/skills.json` for `agy`. For Muse, qualify the existing
flat workspace skill layout, with individually reviewed per-skill links as an
optional pinned-stack route on hosts where the links have been demonstrated.
Keep ordinary project `AGENTS.md` as the rules entry point. Preserve project
settings and validate effective scope with a fresh outside-workspace control.

Consider a native binding independently for each host after its plan's
promotion gate passes. Use native repository scope where demonstrated. Any
launcher that establishes alternate configuration or trust authority requires
separate approval of its design. Missing, mismatched or inherited sources keep
activation pending. A user-wide install or trust change does not resolve a
project-scope failure.

## Consequences

Workspace documentation can qualify independently on each CLI. The two routes
have different collision risks and verification requirements. Exact-source
staging adds disk use and a manual Tier 1 update step. Tier 2 adds recurring
native checks, artifact ownership and rollback duties. Companion vendors retain
independent releases. Backplane stays deferred.

## Confirmation

Review both plans and preserve the exact reviewed edition and separate explicit
approval before dependent implementation. Qualification requires root, nested,
outside, duplicate-source and mixed-host evidence. Native promotion additionally
requires scope-preserving installation, update, rollback and removal in a clean
profile. [Antigravity plan](../plans/2026-12-09-agy-harness.md) ·
[Muse plan](../plans/2026-12-09-muse-harness.md)
