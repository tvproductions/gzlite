# Roadmap

Future milestones and deferrals are listed here. Use the [issue tracker](https://github.com/tvproductions/gzlite/issues)
for individual work, the [changelog](CHANGELOG.md) for shipped changes, and
[GZ Lite 0.24.0's tagged roadmap](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md)
for earlier release scopes and verification evidence. The completed template
update and rollback milestones are in the
[0.26.0 release evidence](docs/evidence/2026-12-16-0.26.0-release.md). The adopter
naming and layout rollout and publisher cognitive remediation are in the
[0.27.0 release record](docs/handoffs/2026-12-17-mandatory-adopter-naming-layout-handoff.md#release-and-checkout).

## Next work, in recommended order

The order reflects priority.

### Close remaining native/platform proof gaps

Qualify CLI harnesses and tools. Verify Windows CLI repository scope and
skill materialization and the remaining CLI discovery and invocation gaps.
Record exact host and source versions, fresh root and outside controls, and
user-setting preservation. Verify XPPython3 after 0.27.0 when an embedded host
is available.
[Native discovery](docs/structure.md#native-development-skills) ·
[macOS host results](docs/evidence/2026-12-17-native-platform-discovery.md) ·
[Claude Code](docs/evidence/2026-12-17-claude-code-project-discovery.md) ·
[OpenCode nested server](docs/evidence/2026-12-17-opencode-nested-discovery.md)

### 0.28.0 verification scope

Use focused checks for routine commits in the publisher and both Python adopter
lanes. Run full suites once per required integration environment using locked
`unittest-parallel`. Reuse matching results across hooks and closeout. Keep the
first-adoption and release acceptance gates on settled candidates. Verify mixed
commit routing, full-suite discovery and failure propagation, the worked
workspace and standalone X-Plane environments, and the shipped adopter
instructions. [ADR-0019](docs/decisions/ADR-0019-001-assign-full-adopter-verification-to-integration.md)
governs the focused hook and direct CI verifier. This minor includes
the lock refresh previously proposed for 0.27.1 and the repeated Git lookup
fix for guarded update and rollback. The published baseline is
v0.27.0 at `6d6b8bedf0e09e62d25f59578e495f25b7ba2727`.
[Verification policy](docs/engineering/verification-policy.md#verify-dependency-and-tool-updates) ·
[Cadence evidence](docs/evidence/2026-12-19-verification-cadence.md) ·
[Maintenance evidence](docs/evidence/2026-12-19-dependency-maintenance.md)

### Qualify Google Antigravity CLI workspace compatibility

Qualify an opt-in `agy` workspace using the adopter's existing `AGENTS.md`
and exact-SHA Superpowers and gz-skills checkouts. Require isolated root,
nested, outside and mixed-Codex evidence. First-class host support depends
on repository-owned activation and duplicate-source behavior.
[Antigravity plan](docs/superpowers/plans/2026-12-09-agy-harness.md)

### Qualify Muse Code workspace compatibility

Verify `AGENTS.md`, trust behavior and project skill discovery in an isolated
Muse profile. First-class support depends on demonstrated project-scoped
installation or a separately approved scoped launcher. Both harness
proposals are unscheduled and can qualify independently.
[Muse plan](docs/superpowers/plans/2026-12-09-muse-harness.md) ·
[Harness design](docs/superpowers/specs/2026-12-09-agy-and-muse-harness-design.md)

### Make adoption acceptance independently inspectable

Design a read-only report for explicit lane, managed configuration,
Python conformance, native discovery, and release eligibility. Keep existing
project authorities and the upstream profile schema. Require controls for
missing, failed, stale and inapplicable evidence, absent lane, and exceptions
with an owner and revisit condition. Prepare a new PRD and bounded scope
before selecting 1.0.0.
[Strict-adoption design](docs/engineering/strict-adoption-design.md)

#### Design-stage adopter acceptance case

Use an invented project to verify reporting before implementation planning.
For an initial release, require a bounded scope, resolved requirement IDs,
exclusions and measurable acceptance criteria. For a major, require the new
version-specific PRD. Report applicable approved ADRs and exact-edition gaps
for any new architectural decisions. Exercise negative cases for missing
scope, unresolved requirements and a wrong ADR edition, plus a valid control.

### Lite management records and follow-through

- Design prospective typed commit records and verify resulting Git commits,
  including merge, squash, revert and copied-metadata cases.
- Design and qualify lite-to-heavy transfer using Backplane's native
  identities and relationships. Preserve criteria, history and unresolved work
  and switch authority only after verified arrival.
- Apply the [design-stage acceptance case](#design-stage-adopter-acceptance-case)
  to the relevant lite records. Keep both deliverables independently scoped.

## Parallel maintenance

Review continuing Dependabot findings against both baseline locks. Resolve
any remaining root build-only coverage and embedded-host verification
questions. Keep adopter schedules and approvals project-owned.
[Dependabot scope](docs/engineering/dependabot.md)

## Unscheduled upstream dependencies

### Backplane readiness

Require upstream host and adapter acceptance and reviewed combined-stack
evidence before enabling Backplane. Preserve adopter lifecycle authorities
and obtain explicit adoption. [Backplane policy](docs/adoption.md#maintaining-the-adopted-stack)

## Python engineering policy follow-up

Resolve ownership of shared versus project-local analysis utilities. Review
released coverage for Python-version idiom and standard-library review before
adding workflow routing. Keep cohesion and its verification adopter-owned.
Refresh applicable [on-demand evidence](docs/engineering/python.md#adoptionrelease-analysis-and-on-demand-hygiene)
against the actual candidate at release preparation.

The broader Ruff and ty proposal, majority-rule quota and wider naming
remediation remain deferred. Review a separately supported cognitive
measurement route for standalone Python 3.12 and embedded XPPython3 if needed.
[Naming proposal](docs/evidence/2026-11-14-naming-layout-proposal.md) ·
[Cognitive policy](docs/engineering/cognitive-integration.md#completion-still-required)

## Later extensions requiring separate design

- Qualify [a separate Go tier](https://github.com/tvproductions/gzlite/issues/21)
  under its own runtime and verification baseline.
- Define language, environment and product-specific support beyond the current
  Python baseline.
- Consider adopter-selected product templates and registration for
  project-owned operational plugins.
