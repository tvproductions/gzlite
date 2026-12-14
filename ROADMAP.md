# Roadmap

Future milestones and deferrals are listed here. Use the [issue tracker](https://github.com/tvproductions/gzlite/issues)
for individual work, the [changelog](CHANGELOG.md) for shipped changes, and
[GZ Lite 0.24.0's tagged roadmap](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md)
for earlier release scopes and verification evidence.

## Selected 0.25.0 scope — clarify planning and shipped-change records

The published baseline is **0.24.0** at
`b8d7e65e68d18fed488c555f98b82aeece934f27`. The proposed **0.25.0 minor**
introduces an adopter-facing artifact requirement. Keep planned changes in
the roadmap or issue tracker and record only verified, committed changes
in the changelog at publication. [Artifact boundaries](docs/versioning.md#roadmap-and-changelog)

The [lite view decision](docs/decisions/ADR-0017-001-limit-lite-views-to-their-release-boundaries.md)
governs generated views. Acceptance requires packaged adopter instructions,
the publisher release-integrity check, and
lite view checks for existing and new adopters. Exercise published and
unpublished changelog entries, partial milestones, remaining deferrals,
historical cutover, and repeat rendering. Use normal Git verification and
keep the published version mirrors until the authorized release commit.

Adopters reconcile the guidance through their normal template update process.
Generated views use the existing sidecars and render command. Adopter
repositories, native activation, and Backplane rollout have their own
authority and fall outside this release scope.

## Next work, in recommended order

### House naming and layout — deferred enforcement

Review the broader Ruff and ty enforcement proposal, majority-rule quota,
and remediation scope. Select a bounded adopter migration and demonstrate
its declaration, artifact, and hook behavior. Reuse applicable decisions and
obtain approval for any new architectural choice.
[Proposal evidence](docs/evidence/2026-11-14-naming-layout-proposal.md) ·
[House policy](docs/engineering/naming-and-layout.md)

### Complete an authorized real-adopter pilot

Use xplane-fdau as the proposed pilot, subject to that repository's authority.
Exercise adoption and a later template update against real edits. Preserve
domain code, project records, explicit lane, settings and activation scope.
Record exact source and target versions and revisions. Require Python/Astral
acceptance, fresh native discovery, preservation and rollback evidence.

### Provide reviewed template upgrade and rollback tooling

Design deterministic three-way reconciliation with original, local and target
previews and explicit conflict handling. Preserve adopter edits, managed
records, guidance, host settings and plugin enablement. Verify rollback and
installed behavior with invented fixtures and an independently authorized
pilot. [Current update workflow](docs/updating.md)

### Close remaining native/platform proof gaps

Prioritize Codex, Claude Code, OpenCode v2, Google Antigravity CLI, then Muse
Code. Verify the Codex Desktop picker and model-visible invocation, Windows
repository scope and skill materialization, and the outstanding discovery
paths on other hosts. Record exact host and source versions, fresh root and
outside controls, and user-setting preservation. Verify XPPython3 in the
actual embedded host. [Native discovery](docs/structure.md#native-development-skills)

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

### Cognitive engine integration

When a shared engine candidate is available, qualify the selected CPython AST
approach at ceiling 15 with independent corpus evidence, including keyword
conditionals and functions under module-level loops and match statements.
Revisit the current deferral at release preparation and candidate delivery.
[Integration boundary](docs/engineering/cognitive-integration.md) ·
[Tracking issue](https://github.com/tvproductions/gzlite/issues/1)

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

## Later extensions requiring separate design

- Qualify [a separate Go tier](https://github.com/tvproductions/gzlite/issues/21)
  under its own runtime and verification baseline.
- Define language, environment and product-specific support beyond the current
  Python baseline.
- Consider adopter-selected product templates and registration for
  project-owned operational plugins.
