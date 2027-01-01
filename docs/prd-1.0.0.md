# GZ Lite 1.0.0 PRD

**Draft for maintainer review.** R1–R4 are the current working scope. The
[first acceptance review](requirements/python-r1-r4.md) records partial results.
R6–R14 are proposed product commitments for review against the
[0.32.0 baseline](../CHANGELOG.md). R5 was the cross-project comparison.
Its number stays retired so old references keep their meaning. See
[how Python and Go relate](#how-python-and-go-relate).

## Product outcome

A maintainer can give an agent a Python project, establish a consistent
engineering workflow and direct the agent toward a product release. The
maintainer decides what the product should do. The agent can explain why
each proposed change belongs, carry out authorized work and show what shipped
without asking the maintainer to settle the same policy on every task.

## Who uses GZ Lite

GZ Lite gives a Python project the instructions, tools and records an agent
needs to work under the maintainer's rules across sessions and releases.
The unit of adoption is one project. A maintainer should be able to clone it
on a second machine and establish which rules, tools and decisions apply
without reconstructing the original conversation.

| User and starting point | What they need to accomplish | What would break their trust |
| --- | --- | --- |
| Maintainer starting a Python product | Choose a workflow, install a working package and direct its first change. | Starter history appears as product history, or an empty suite certifies a product. |
| Owner of an existing application | See the cost of adoption and keep the application running through migration. | A preview writes files, erases local policy or changes where operators keep settings. |
| Contributor or agent joining midstream | Find the accepted outcome, current work and relevant decision, then deliver a reviewable change. | A stale handoff wins over a deferral or a global plugin silently supplies different instructions. |
| Maintainer supporting several adopters | Identify drift, review one update at a time and recover after a failed change. | Approval for one checkout changes another, or recovery loses edits. |
| Publisher and downstream reviewer | Prove which behavior and artifacts belong to a release and decide whether to adopt it. | A passing build on a different revision or a version string stands in for proof. |

### What people receive

The published starter, installed `gzlite` CLI (also `gzl`), project instructions,
locked component selection and update skill work together. A maintainer can
inspect or repair the adoption from a terminal even when an agent host cannot
load the update skill. The agent uses the same commands and explains their
results. The maintainer owns product decisions, write authority and publication.
[Product entry points](../README.md) · [Ownership](architecture.md)

For example, an existing Python CLI has a local deployment rule and a customer
who depends on its exit codes. The maintainer wants to improve error messages.
They can preview adoption without touching that rule, give the agent one
accepted criterion, watch a failing test expose the bad message, and review
the fix with its help text and exit codes. A second contributor can resume
the work, identify what remains unapproved and verify the installed command.
Months later the maintainer can update the starter, recover the prior setup
if necessary and show which product release first included the fix.

### Where to start reading

| Maintainer's question | Requirements |
| --- | --- |
| Can I bring this into my project safely and prove the result? | R6 adoption, R2 Python, R7 configuration, R8 verification |
| Can I give an agent real work and keep control across sessions? | R1 selection, R9 delivery, R10 records, R11 handoff |
| Can I trust what my tools load and recover from a bad update? | R3 host scope, R12 migration and recovery, R13 maintenance |
| Can I see what shipped and reproduce it as a consumer? | R4 release history, R14 distribution |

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

**Review exercise.** Give a fresh session an accepted requirement to preserve
local edits during an upgrade. Include a conflict preview, an unrelated theme
change carrying the same ID and a fix linked to a missing criterion. Only the
preview qualifies. Check the agent's explanation against the actual files
and expected result. Then defer the preview and resume from a handoff that
still names it as next. The selection must be empty and all three proposals
must remain recoverable. Repeat without acceptance and confirm planning stops.
After a simulated 1.0 release, reject a retitled copy and accept a separately
reviewed 2.0 PRD with its own outcomes. The [release check](engineering/release-guards.md)
rejects a repeated body across tagged majors. The maintainer reviews whether
the outcomes themselves justify a new major.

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

**Acceptance in both lanes.** Exercise new and existing projects in Lite and
Heavy using the same [Python checks](engineering/astral-acceptance.md).
Record the interpreter, lock and tool versions. Sync with locked uv, check
Ruff lint and formatting, run ty, then build and run the installed package
outside the checkout. Preserve existing project behavior across migration.
Verify that a failing product unittest blocks acceptance. Replace the required
unittest invocation with a different runner that exits successfully and
confirm verification still fails. Restore unittest and show the passing case.
An unavailable Heavy environment leaves that result open.

For this publisher, show that a push or PR runs lint and affected tests, a
scheduled run exercises the full suite, and release acceptance requires one
passing full run on the exact candidate. A successful push alone cannot
qualify a release. [Testing rules](../AGENTS.md#how-testing-works) ·
[Workflow](../.github/workflows/check.yml)

### R3. Keep project tooling scoped and updatable

- **R3.1** On each claimed host, a fresh session at the root and in a nested
  directory can invoke the intended skill from the recorded revision. An
  outside project and user settings retain their prior state.
- **R3.2** A maintainer can preview an upgrade from the published baseline,
  inspect local edits, apply the reviewed changes and recover the prior
  selection. Verify the source revision and repeat discovery after recovery.

**Host evidence.** For each claimed host and operating system, record the
host version, installed component revisions, skill invoked and observed
result at all three locations before upgrade, after apply and after rollback.
Compare user settings and the outside project with their original state.
Catalog listing alone cannot establish invocation. The [0.32.0 host review](requirements/2026-12-28-adopter-documentation-and-verification.md#host-evidence-and-limits)
covers Windows Codex discovery on 0.31.1. Repeat against the selected bundle
and qualify project-local Claude discovery before claiming those combinations.
For embedded XPPython3, exercise a consuming plugin's entry point, settings
and expected behavior in the simulator. Interpreter startup proves only startup.

### R4. Ship a bounded increment and preserve its history

- **R4.1** A maintainer can select a subset of a milestone, follow each
  included item to its criterion and observed result, and identify what
  remains open after publication. Preserve existing project authorities in
  both lanes.
- **R4.2** A maintainer upgrading from 0.32.0 can identify affected commands,
  managed files and compatibility decisions before applying the upgrade.
  Every incompatible change has a documented migration and recovery path.
  A published release resolves to its exact tag, revision and shipped changes.
- **R4.3** From a fresh checkout, trace one merged change and one squashed
  change to the original requirement, landed revision and observed result.
  Revert one before tagging. The history must show both actions and exclude
  the reverted behavior from the shipped outcome. A commit that copies the
  same work ID without delivering the change cannot count as evidence.
  Repeat using each lane's existing records and leave unrelated work open.

**Upgrade evidence.** Retain the [installed 0.31.1 to 0.32.0 rehearsal](handoffs/2026-12-29-003059Z-gzlite-0.32.0-publication-handoff.md)
as a regression case. Start the next review from the exact 0.32.0 tag.
Include local guidance and an unresolved edit. Confirm the preview names
the conflict and blocks writes. After reconciliation, compare the installed
result with the approved diff and repeat the preview after rollback.
For projects without runtime settings, exercise [both verification commands](project-configuration.md#projects-without-runtime-settings)
with the declaration and confirm a failing product test still fails.
Check the [command reference](engineering/documentation.md) against the
upgraded program for missing and obsolete options.

## Proposed requirements for review

These proposals describe what maintainers should be able to rely on in 1.0.
Several have commands in 0.32.0. A command's existence gives us a place to
start testing. The maintainer can accept, revise or defer each proposal.

### R6. Adopt the starter without giving up project ownership

A maintainer can answer three questions before writing anything. Which release
am I adopting? Which files will change? Which decisions stay with this project?

- **R6.1** Start in an empty directory, a repository copied from the template
  and a working application. Identify the product root and its own release
  history in each. Resolve the published starter tag to a full commit and
  compare the bundle with that source. A mismatched revision stops adoption
  before any write. A copied starter changelog cannot establish a product release.
- **R6.2** In the working application, run `backport` and preview `configure`.
  Show the affected paths, existing owners and conflicts. Leave the index,
  worktree and user configuration unchanged. After authorized reconciliation,
  compare the actual writes with the reviewed plan. Preserve a project rule,
  an existing hook and an unrelated dirty file. A second preview has no
  outstanding managed changes.
- **R6.3** Leave the workflow choice unset. The result must say selection is
  pending. Choose Lite or Heavy explicitly through `project-settings` and
  read it back. Keep that choice through updates. Demonstrate that selecting
  Heavy alone cannot turn on a companion, replace a tracker or prove readiness.
- **R6.4** Ask a second maintainer to accept the checkout. They can distinguish
  configuration, the chosen lane, Python conformance, native invocation and
  product behavior from the owning records. Remove the invocation evidence.
  Configuration remains verifiable and the host claim stays open.

[Adoption paths](adoption-0.5.md) · [Lane policy](baseline-policy.md) ·
[Read-only inventory](backport.md)

### R7. Preserve the application's settings and data

An operator can upgrade the development workflow without losing an existing
deployment, and a library with no runtime settings can stay configuration-free.

- **R7.1** Inventory the application's actual file, environment inputs,
  precedence, loader, data paths and restart behavior. Keep operator settings
  distinct from development metadata and the agent's choice of workflow.
  After migration, repeat a representative invocation from another directory.
  Verify that the same input wins and the same data reaches the consumer.
- **R7.2** For a configuring application, lock Pydantic Settings at the owning
  package and exercise the installed loader with a nondefault value. Show
  that it changes the intended behavior. A missing file, an invalid field
  or an invalid explicit path must fail before writing output. Use a sentinel
  secret and confirm diagnostics and saved evidence omit it. Reinstall the
  wheel and compare the operator's file with the original bytes.
- **R7.3** For an argument-only library, declare `runtime_settings = "none"`.
  Both settings verification and project verification report the exemption.
  Product failures still block. Remove the declaration or combine it with a
  loader and verify the two distinct errors. Adding runtime configuration
  requires reassessing the declaration.

[Configuration contract](project-configuration.md) ·
[Installed behavior](engineering/application-foundations.md)

### R8. Know what a passing check actually covered

A maintainer can start with an empty project, add the first meaningful test
and keep that test effective as the product grows.

- **R8.1** Run `verify` on a supported scaffold. Show exactly which preparation
  checks passed and why product tests are inapplicable. Add source without
  changing the hook. Verification must now block until a real adopter test
  passes. Empty discovery, all-skipped tests and a runner that just returns
  zero each fail independently.
- **R8.2** Add an independently owned tools suite. Break only that suite and
  show that a passing application suite cannot hide it. Move a test outside
  both declared roots. Identify the omitted file. After repair, run each
  declared suite once in its intended locked environment and retain the
  original failure details when it fails.
- **R8.3** Change one product module and demonstrate the project's affected
  test selection. A broken unrelated test must remain visible on the
  scheduled run and must prevent release of the affected candidate. Compare
  discovery, hooks and hosted checks before and after a verifier upgrade.
  Preserve separately owned coverage and deployment checks.
- **R8.4** In each supported project shape, distinguish what the helper can
  verify from what the adopter must exercise. A standalone CLI result cannot
  certify a workspace member, installed service or simulator plugin. Record
  the actual consumer check or leave its claim open.

[Verifier setup](adoption-workflow.md) · [Test ownership](engineering/verification-policy.md)

### R9. Delegate a change and review the result

An agent can carry a scoped request from a failing example to a reviewed
change. Another contributor can tell what was authorized, who decided a
tradeoff and what the customer can now do.

- **R9.1** Give the agent a bug with a known expected result and a proposal
  that changes public behavior. For the bug, reuse the governing decision
  and reproduce the fault through the public interface. For the proposal,
  surface the unresolved choice before implementing behavior that depends
  on it. Preserve the project's own instructions and operational skills.
- **R9.2** Use the starter to identify scope and judge completion, Superpowers
  to guide development and gz-skills for applicable engineering checks.
  Exercise a request involving an approved architectural decision. If the
  approval names a different edition, keep dependent work blocked and let
  independent authorized checks continue. A skill cannot grant approval.
- **R9.3** Change a command option and an exit code. Update help, its indexed
  manpage, executed example and relevant public reference in the same change.
  Require a useful diagnostic and a stable machine-readable result where
  reporting applies. Remove one option from the page and add an obsolete one.
  The routine project test catches both directions of drift.
- **R9.4** At review, link the original failure, changed behavior, passing
  check and unresolved limits to the work item. A request for local work
  cannot by itself authorize remote issue edits, publication or global
  installation. A reviewer can see whether any such effects occurred.

[Workflow owners](architecture.md) · [Decisions](engineering/architectural-decisions.md) ·
[Command and API documentation](engineering/documentation.md)

### R10. Keep one authoritative history of project work

A small team can use local Lite records without a hosted tracker. A team
with established records can retain its own source of truth.

- **R10.1** In a new Lite project, preview the twelve managed paths. Apply the
  reviewed plan and verify the tracked result in a clean checkout. A changed
  input invalidates the reviewed plan. An unselected profile or a project
  using another authority cannot silently acquire Lite records.
- **R10.2** In a working project, preserve published wording, dates, order and
  links to the archived source. Each published entry must be recoverable
  exactly once. Change the source between preview and apply. The old record
  must remain authoritative until reconciliation succeeds.
- **R10.3** Edit a requirement and render the affected views. Preserve owner
  prose and line endings outside managed regions. Detect a hand-edited
  generated section before replacement. Show that shipped work leaves the
  roadmap, open work stays visible and draft entries stay out of the published
  changelog.
- **R10.4** Interrupt a multi-file write. Inspect recovery before applying it.
  Verify a consistent set of source files and views, and refuse to overwrite
  an intervening owner edit. Repeat the history review with an existing
  external tracker and confirm that its authority stays intact.

[Records ownership](adoption-workflow.md) · [Publication rules](versioning.md)

### R11. Hand work to another session without losing decisions

A contributor can pause a change, switch machines or agents and resume from
one known place without reconstructing decisions from chat.

- **R11.1** Save the current work, observed result, blocker, next authorized
  step and links to the governing evidence. A fresh session reads the same
  target and revision. Exercise both a project-owned prose continuation and
  an existing Lite execution record. Preserve surrounding notes.
- **R11.2** Have two sessions read the same revision. The first save wins.
  The second must expose the stale revision and preserve the first writer's
  text. An ambiguous target blocks a save. A branch change on resume prompts
  a comparison with the live worktree before acting on the saved recommendation.
- **R11.3** Demonstrate a local-only handoff with no remote writes. Separately
  exercise authorized synchronization in a disposable remote. A blocked push
  leaves a readable local continuation and identifies what failed. A successful
  sync identifies the remote revision and the evidence available for it.

[Continuation commands](adoption-workflow.md) · [Resume rules](engineering/verification-policy.md)

### R12. Migrate, repair and recover an adoption

A maintainer can move an older project forward without discarding independent
edits or guessing which version owns a file.

- **R12.1** Distinguish a first adoption, a recognized legacy lock, a current
  adoption and a checkout with ambiguous ownership. Preview legacy migration
  separately from updating the starter. A mixed or unknown source stops the
  write and identifies the evidence needed to resolve it. Keep the old source
  and the adopter's product version recoverable.
- **R12.2** Compare original, local, target and proposed instructions. Include
  local policy and an overlapping edit. Show the conflict and affected file.
  Reviewers can resolve the proposed text without editing live files.
  Reject unresolved conflicts and changed inputs after review. Applying
  the approved fingerprint writes the approved bytes and preserves unrelated
  settings. Repeating an unchanged operation proposes no further writes.
- **R12.3** Interrupt apply on a supported filesystem. A pending operation
  blocks competing writes. Preview recovery separately, reject stale approval
  and recover the original state. For a completed update, preview rollback by
  update ID and use its own approval. Compare the lock, local guidance and
  project activation before and after recovery, then repeat R3 discovery.
- **R12.4** In a checkout with the correct recorded release and broken local
  activation, repair only the affected project. An update, installation and
  activation each require their own authority. A missing native prerequisite
  must leave a precise pending action with user settings intact.

[Legacy migration](migrating-from-gz-starter.md) · [Review and undo](updating.md) ·
[Host setup](adoption.md)

### R13. Keep tools, dependencies and skills current across projects

A maintainer can distinguish a read-only check from an authorized update and
identify exactly which projects still need attention.

- **R13.1** Compare recorded, installed and published versions at session start.
  Include the starter, its components, runtimes, tools and relevant project
  locks. Simulate an unreachable source. Report unknown freshness for that
  input and preserve the lock, environment and activation during assessment.
- **R13.2** For authorized maintenance, reconcile declarations, locks, hooks,
  CI, build requirements and affected consumers across supported families.
  Exercise one family change and one constrained host. Show the new installed
  behavior and preserve the reason, owner and revisit condition for a real
  exception. An unresolved migration stays open.
- **R13.3** A maintainer who needs a local skill snapshot can inspect a source,
  install selected skills in the chosen destination and use the lock to
  distinguish intact, changed and missing files. Preview updates across two
  projects. Modify one installed skill locally. The review must identify it,
  preserve its edits and show the independent result for the other project.
  A lock write failure must preserve the prior usable selection.
- **R13.4** A catalog owner can inventory skills and find a mismatched pin,
  missing route or inconsistent activation rule. An adopter can locate an
  indexed line-ending defect and unsafe subprocess decoding. Run both audits
  against clean and defective fixtures and verify they leave inputs unchanged.

[Maintenance policy](baseline-policy.md) · [Update ownership](updating.md)

### R14. Deliver a starter release an adopter can independently verify

A publisher can show that the release a downstream maintainer installs
contains the reviewed instructions, commands, policies and component choices.

- **R14.1** Compare the bundle, marketplace entries, plugin manifests, lock,
  generated resources and package metadata wherever they mirror the same
  fact. Alter one pin and one packaged instruction separately. Identify the
  inconsistent file and withhold the candidate until the sources agree.
- **R14.2** Build the distribution from the selected source. Install its wheel
  in a clean environment outside the publisher. Exercise the CLI, update
  guidance and package resources without importing the source checkout.
  Use the published revision explicitly for adoption. Preserve an existing
  product's identity and confirm its own version can differ from the starter's.
- **R14.3** Verify the annotated tag, peeled commit, release notes, version
  mirrors, candidate checks and published target. A wrong target, moved tag
  or passing result for a different revision blocks the corresponding claim.
  Show that an adopter can retrieve the historical source and follow the
  migration and recovery steps from R4 and R12.

[Release checks](engineering/release-guards.md) · [Artifact checks](../tools/verify_distribution.py)

### Evidence to review before committing to scope

Use these examples to decide which existing behaviors to keep as 1.0 promises.
They identify where to look and which question the reviewer still needs to
answer. Each proposed requirement remains unassessed for 1.0.

| Proposal | Start with the current product | What to demonstrate as a user |
| --- | --- | --- |
| R6 | [Source identity](../tests/test_releases.py) and [managed files](../tests/test_starter.py) | Adopt a dirty application twice and explain every remaining difference. |
| R7 | [Loader and exemption cases](../tests/test_verification.py) | Exercise the installed consumer, including invalid input and operator-owned data across reinstall. |
| R8 | [Test discovery controls](../tests/test_verification_unittest.py) | Move from scaffold to a failing application test with the same hook. Prove a dropped suite is visible in CI. |
| R9 | [Decision policy](engineering/architectural-decisions.md) and [reference comparison](engineering/documentation.md) | Have another contributor review the authorized change using only project records and the installed program. |
| R10 | [Adoption](../tests/test_records_cli.py), [views](../tests/test_records_views.py) and [interrupted saves](../tests/test_records_transactions.py) | Reconcile an existing history and verify what a second maintainer can recover in a clean clone. |
| R11 | [Continuation cases](../tests/test_records_continuation.py) | Reconcile concurrent saves and resume after a branch change and a failed sync. |
| R12 | [Legacy migration](../tests/test_migrate.py) and [transaction checks](../tests/test_update_transaction.py) | Recover a supported checkout with edited guidance, then verify the product and host separately. |
| R13 | [Catalog](../tests/test_catalog.py), [snapshots](../tests/test_vendor.py) and [portability](../tests/test_portability.py) | Explain one blocked project, one successful update and one unavailable upstream without losing local edits. |
| R14 | [Tag checks](../tests/test_release_check.py) and [distribution checks](../tools/verify_distribution.py) | Have a consumer reproduce the release identity and use the installed artifact in a second checkout. |

## How to judge the whole product

Use the same small Python program for the following three reviews. Give it
a documented exit code, a real failing input and one operator-owned file.
Keep its identities and history between reviews. A new maintainer should
be able to repeat the observations from the project and its release records.

| Review | What the maintainer does | What decides the result |
| --- | --- | --- |
| First working checkout | Start from the published starter in a new project. Repeat in a working project with its own policy, edits and release history. | Both installed commands work outside the checkout. The established project retains its contract, settings, ownership and release identity. An unconfigured host remains visibly unqualified. |
| One change across two sessions | Authorize a diagnostic fix, defer a new feature and hand off after reproducing the failure. Change a priority before a fresh session resumes. Ship only the fix in a disposable release exercise. | The next session respects the deferral. The installed command gives the improved message and preserves its exit code. Help, reference, tests and tagged history agree. A reviewer can locate the deferred feature. |
| Six months later | Use a clean machine and the installed CLI. Resolve the old source, compare a newer release, introduce an overlapping edit and interrupt the reviewed update. Recover and repeat the original product check. | The old product works again with its local edits. The outside project and user defaults are unchanged. A stale approval cannot repeat the write. The maintainer can identify exactly what remains to retry. |

For every claim, name the candidate revision, supported environment, starting
state, action, expected result, observed result and retained evidence. Reuse
the project's issue, decision, CI or release record. A demonstration can
satisfy several criteria when it covers the same inputs and revision. Record
which criterion failed when a control produces the wrong result. Keep a
missing host run open and give any exception an owner and revisit condition.

Three failures deserve explicit attention in every review. An unapproved write
to the project or user profile, loss of project data, or a false passing result
blocks acceptance of the affected workflow. Reproduce the failure on an
invented checkout, demonstrate the correction and retain the negative case.
An adopter-specific exception requires the existing approval procedure.

## How Python and Go relate

**The Python maintainer selects the Python requirements and judges the Python evidence.**
[GZ Go Lite](https://github.com/tvproductions/gzglite) owns its requirements,
tools, implementation, verification and release schedule. The projects can
borrow ideas without waiting for each other to ship.

When a Python change affects a shared command, adoption, managed files or
release behavior, compare the same inputs, preserved state, writes, failures
and results against a specific Go revision. Record differences and their
reasons with the change. If Go evidence is missing, mark the comparison
unverified and limit the claim to Python.

For example, both projects check the release tag against the source commit.
Go v0.2.1 uses Go tests and Python 0.32.0 uses unittest. The Go draft's R2
links work selection to requirements. The R1 examples above could inform
that review, but Go results for those cases remain unverified.
[Go v0.2.1 checks](https://github.com/tvproductions/gzglite/blob/76a93efeb5cc72e9b4d4a078dda68ce88e933c7b/.github/workflows/verify.yml) ·
[Go release source](https://github.com/tvproductions/gzglite/blob/76a93efeb5cc72e9b4d4a078dda68ce88e933c7b/internal/release/release.go) ·
[Go draft](https://github.com/tvproductions/gzglite/blob/54ffed7ee064be96f56c094e6f18b816df60f0f6/docs/prd-1.0.0.md) ·
[Go comparison guide](https://github.com/tvproductions/gzglite/blob/54ffed7ee064be96f56c094e6f18b816df60f0f6/docs/feature-parity.md)

## Boundaries and release decisions

Parcel Count and the combined adoption report are deferred until after 1.0.
Heavy workflow activation depends on
separate qualification and explicit adoption. The initial proposal covers
Python projects under the existing supported host and runtime policies.

For each criterion, compare the shipped behavior with the required outcome.
Link existing evidence where it suffices. Put a concrete missing capability
on the [roadmap](../ROADMAP.md) only after its requirement is accepted.
The maintainer selects each release separately. Record acceptance against
the reviewed PRD revision before selecting scope.
