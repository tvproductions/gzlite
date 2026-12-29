# GZ Lite 1.0.0 PRD

**Draft for maintainer review.** This draft began with
[0.31.1](https://github.com/tvproductions/gzlite/tree/6c3109f1c37d4c7b87ddb792013d8d6f042a122d).
Review it against the [0.32.0 release](../CHANGELOG.md).
The maintainer has required PRD-driven planning and the prescribed Python
toolchain. The proposed 1.0 boundaries below await product review.

## Product outcome

A maintainer can give an agent a Python project, establish a consistent
engineering workflow and direct the agent toward a product release. The
maintainer decides what the product should do. The agent can explain why
each proposed change belongs, carry out authorized work and show what shipped
without asking the maintainer to settle the same policy on every task.

## Requirements

### R1. Plan from product requirements

The next major's independent PRD governs every action. The 1.0.0 PRD guides
all 0.x work. Publication of 1.0.0 moves planning to a separate 2.0.0 PRD.
Repeat at each major. Retain the prior PRD with its release history.

Before selecting work, the agent finds the project's next-major PRD or
drafts one with the maintainer. The maintainer owns acceptance. Each roadmap
outcome and its scoped backlog items identify the same requirement and the
observable result they deliver.

- **R1.1** Starting with no PRD, the agent can inventory existing work and
  draft requirements. It must stop work selection and implementation
  planning until the maintainer accepts the governing PRD.
- **R1.2** Given one aligned feature, one unrelated idea and one broken link,
  the agent can select only the aligned feature. It identifies the missing
  or unresolved requirement for each remaining item and preserves both ideas.
  A copied ID pointing to an unrelated criterion fails review.
- **R1.3** On resume, the agent follows the current PRD and roadmap. An old
  handoff cannot reactivate deferred work. If priorities change, the agent
  identifies affected work and rechecks it against the revised requirements.

- **R1.4** Given a feature, a fix, a maintenance update and a verification
  task, the agent shows which criterion each advances or protects. Any action
  without a defensible connection stays unselected. A 1.0.0 publication
  invalidates that PRD as authority for new work. A renamed copy fails the
  independent 2.0.0 PRD requirement.

### R2. Establish the same Python baseline in new and existing projects

The maintainer can preview adoption, preserve project-owned behavior and
identify what must change to meet the [Python baseline](engineering/python.md#toolchain-ownership).

- **R2.1** A new project can build and run its installed package in a clean
  environment. Both lanes require uv, Ruff, ty and unittest. A substitute
  test runner cannot satisfy the unittest requirement.
- **R2.2** An existing project can inventory conflicts and review a migration
  before applying changes. An unresolved conflict preserves local work and
  identifies the affected path. A repeat preview after reconciliation shows
  no unexpected writes.

### R3. Keep project tooling scoped and updatable

- **R3.1** On each claimed host, a fresh session at the root and in a nested
  directory can invoke the intended skill from the recorded revision. An
  outside project and user settings retain their prior state.
- **R3.2** A maintainer can preview an upgrade from the published baseline,
  inspect local edits, apply the reviewed changes and recover the prior
  selection. Verify the source revision and repeat discovery after recovery.

### R4. Ship a bounded increment and preserve its history

- **R4.1** A maintainer can select a subset of a milestone, follow each
  included item to its criterion and observed result, and identify what
  remains open after publication. Preserve existing project authorities in
  both lanes.
- **R4.2** A maintainer upgrading from 0.31.1 can identify affected commands,
  managed files and compatibility decisions before applying the upgrade.
  Every incompatible change has a documented migration and recovery path.
  A published release resolves to its exact tag, revision and shipped changes.

### R5. Maintain one engineering standard across Python and Go

- **R5.1** A maintainer can choose either tier and follow the same workflow
  from adoption through publication. For the same inputs and authorities,
  both tiers preserve the same state, block on the same unmet obligations
  and require equivalent evidence. Only the language and its necessary
  tooling and implementation details vary.
- **R5.2** A change in either tier that drops an obligation, weakens a
  threshold or changes the result of a shared scenario must surface before
  integration. A missing counterpart result leaves parity unverified.
  Exercise this with an unlinked feature, an independent PRD for a second
  major and an attempt to reuse the first major's PRD. The mechanism for
  sharing rules across languages needs separate architecture review.

## Boundaries and release decisions

Parcel Count and the combined adoption report are deferred until after 1.0.
GZ Go Lite owns its own PRD and release evidence for the same user outcomes.
Heavy workflow activation depends on
separate qualification and explicit adoption. The initial proposal covers
Python projects under the existing supported host and runtime policies.

For each criterion, compare the shipped behavior with the required outcome.
Link existing evidence where it suffices. Put a concrete missing capability
on the [roadmap](../ROADMAP.md) only after its requirement is accepted.
The maintainer selects each release separately. Record acceptance against
the reviewed PRD revision before selecting scope.
