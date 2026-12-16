# Roadmap

Future milestones and deferrals are listed here. Use the [issue tracker](https://github.com/tvproductions/gzlite/issues)
for individual work, the [changelog](CHANGELOG.md) for shipped changes, and
[GZ Lite 0.24.0's tagged roadmap](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md)
for earlier release scopes and verification evidence.

## Next work, in recommended order

The order reflects priority. Work on upgrade previews with invented fixtures
can proceed while the adopter decides whether to authorize a pilot.

### House naming and layout — deferred enforcement

Review the broader Ruff and ty enforcement proposal, majority-rule quota,
and remediation scope. Select a bounded adopter migration and demonstrate
its declaration, artifact, and hook behavior. Reuse applicable decisions and
obtain approval for any new architectural choice.
[Proposal evidence](docs/evidence/2026-11-14-naming-layout-proposal.md) ·
[House policy](docs/engineering/naming-and-layout.md)

### Complete an authorized real-adopter pilot

**Checkpoint 1 — Test the current procedure.** With the adopter's approval,
use the [adoption workflow](docs/adoption-workflow.md) and then the
[current update procedure](docs/updating.md#canonical-sequence) after the
project has made real edits. The proposed pilot is xplane-fdau.

Record the source and target versions and full commit SHAs in the pilot
record. Show that the update preserves domain code, project records, the
selected lane, settings and activation scope. Include Python/Astral acceptance,
fresh native discovery and a demonstrated rollback. This establishes what
the existing procedure can do before the new tooling is available.

### Provide reviewed template upgrade and rollback tooling

[Pending 0.26.0 scope and acceptance criteria](docs/evidence/2026-12-16-0.26.0-release.md)

An adopter should be able to see which edits an update would affect and
reverse the update if needed. Start with an invented fixture where the
adopter and template change the same setting. The preview must consistently
show the recorded original, local value and proposed target, identify the
conflict and leave the file untouched until the adopter resolves it.

**Checkpoint 2 — Verify the tooling on real edits.** Once the fixture passes
an update and rollback, obtain authorization covering the tooling trial.
The same project can host both checkpoints if its approval covers both.
Repeat the reviewed update and rollback with the tool. Show that the update
preserves local edits, managed records, guidance, host settings and plugin
enablement. Verify that rollback restores the prior files, provenance and
working installation. Link these results separately from the
[current procedure pilot](#complete-an-authorized-real-adopter-pilot)
in the work record before accepting the tooling.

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

### Reduce measured cognitive complexity

The starter maintainer owns the existing violations in the qualified
`gz-mindload` publisher baseline. Select bounded fixes by component, compare
each affected scope with the baseline, and keep the measured ceiling at 15.
Revisit the remaining failures at release preflight. Review a separately
supported route for standalone Python 3.12 and embedded XPPython3 if required.
[Publisher baseline](docs/evidence/2026-12-14-gz-mindload-qualification.md) ·
[Acceptance policy](docs/engineering/cognitive-integration.md#completion-still-required)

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

## Later extensions requiring separate design

- Qualify [a separate Go tier](https://github.com/tvproductions/gzlite/issues/21)
  under its own runtime and verification baseline.
- Define language, environment and product-specific support beyond the current
  Python baseline.
- Consider adopter-selected product templates and registration for
  project-owned operational plugins.
