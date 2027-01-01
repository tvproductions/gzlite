# Can a maintainer verify adoption from a fresh checkout?

**Criteria accepted · January 1, 2027.** The [roadmap](../../ROADMAP.md#brownfield-workflow)
proposes 0.33.0 → 0.34.0. Requiring proof on first adoption and upgrade adds
an obligation across both paths, which makes this a proposed minor under the
[version policy](../versioning.md#required-version-decision-procedure).
The published baseline is [v0.33.0](https://github.com/tvproductions/gzlite/releases/tag/v0.33.0)
at `080ab9b0a0ea32d1f1adb57e7401a3c917cd33ec`. The handoff is the only
subsequent change at `f4881fb`.

**Decision.** The maintainer replied “accept” on January 1, 2027 to the
request to accept the four outcomes below against the
[1.0 PRD at 24c32a8](https://github.com/tvproductions/gzlite/blob/24c32a80e6df496eb1021c9a20c86b0a9dbde6e9/docs/prd-1.0.0.md#r10-keep-one-authoritative-history-of-project-work)
for first adoption and upgrades. The reviewed document has Git blob ID
`c12f249e0a0d1d7623e8995623aaca0f1a301114`. R1 and R4 govern selection and shipment. R10.1–4
describe parts of the records lifecycle. The draft allows a team to retain
its own system indefinitely. The accepted minimum preserves those owners
during reconciliation and requires one verified Lite or qualified Heavy
workflow to declare adoption complete. The broader draft and release selection
remain open. See the [rehearsal results](#rehearsal-results) for open checks.

## Adoption decision

The maintainer approved the decision model on January 1, 2027 after
reviewing the three results and the division of responsibility. Require a
separate, repeatable, read-only review on first adoption and upgrade.
Keep Python verification and local records validation available throughout
reconciliation. The maintainer owns the final decision.

| Result | Evidence and next action |
| --- | --- |
| Incomplete | A required fact is missing, stale or disputed. Identify the source, owner and repair. Recheck after reconciliation. |
| Ready for review | Automated checks pass. Show the criterion, approval, resumed work, release scope and publication evidence for human inspection. Keep adoption pending. |
| Accepted | The project's existing adoption record contains the maintainer's decision for the reviewed revision and the evidence still checks out. |

An approved increment A can coexist with merged work B awaiting a release
decision. Flag a shipment claim for B against the approved scope. Even when
the records agree, the maintainer compares the actual tagged behavior with
the approved outcome. A later correction to the evidence requires fresh review.

## What passes today

The [greenfield CLI fixture](../../tests/test_records_cli.py#L13) passed on
the baseline plus handoff with Python 3.14.11. It initializes a Lite project
without seeds, commits the result and passes `records check --require-tracked`
before adding a single change. [Initialization](../../src/gzlite/records/plans.py#L193)
supplies six empty collections. A maintainer still has no criterion to select,
work to resume or release decision to inspect.

The [adoption guide](../adoption-workflow.md#adopt-the-lite-management-records)
asks the owner to review remaining dispositions. It makes the records
procedure conditional. The [adopter verifier](../../src/gzlite/verification.py#L134)
checks the Python project and applicable tests independently. Neither a passing
Python check nor twelve current files establishes the following outcomes.

Reproduce the observation with
`uv run --locked python -m unittest tests.test_records_cli.RecordsCliTests.test_greenfield_cli_installs_all_twelve_paths_and_verifies_clean_tree`.

## Accepted criteria

Apply each criterion on first adoption and upgrade. For every gap, identify
the affected fact, source and owner, explain what conflicts or is missing,
give the repair and show how to recheck it. Keep adoption incomplete until
the owner can reproduce the result from the reviewed revision.

### 1. Establish who owns each decision (R10.1, R10.2, R10.4)

The [Lite command](../../src/gzlite/records/project.py#L70) requires explicit
Lite settings and rejects a competing gzkit root. The [tracked check](../../src/gzlite/records/history.py#L25)
compares all six Markdown views and six JSON sidecars with the index and HEAD.
It cannot discover every competing tracker or settle which approval governs.

Inventory the governing PRD, decisions, tracker, roadmap, continuation,
release history and evidence with their owners. Reconcile duplicate claims
with those owners. Record which sources stay authoritative, become references
or retire. Keep PRDs and approvals under their own authority as specified in
[ADR-0005 edition 3](../decisions/ADR-0005-003-own-lite-management-records-in-the-starter.md).
For Heavy, require qualification, explicit Backplane activation and equivalent
proof. Until then, report the missing qualification and preserve the existing
workflow. A missing profile or conflicting owner blocks acceptance.

### 2. Select and resume a real outcome (R1, R10.1, R10.3)

The [schema](../../src/gzlite/records/schema.py) resolves typed references and
checks supplied criterion IDs. [Source verification](../../src/gzlite/records/history.py#L169)
reads pinned available evidence. Empty coverage can omit the link entirely.
A readable document can describe a different outcome. A separate
[resume check](../../src/gzlite/records/continuation.py) needs a live selector.

Locate the accepted next-major PRD, exact edition and maintainer approval.
Follow one observable criterion through REQUIREMENTS, BACKLOG and ROADMAP
to WORK. In a fresh session recover the approved scope, evidence, blockers
and next authorized action. Reject a copied ID, stale approval, unresolvable
source or ambiguous continuation. Restore the governing reference, reconcile
the work against its actual text and repeat selection and resume. Preserve
deferred items even when an older note recommends them.

### 3. Distinguish landed work from shipped work (R4.1–3, R10.3)

The [release rules](../../src/gzlite/records/schema.py#L368) check membership,
gate claims and publication references. The [views](../../src/gzlite/records/views.py)
hide published members from the roadmap and omit drafts from the changelog.
An internally consistent publication claim can still describe the wrong
behavior. The [earlier delivery exercise](python-r1-r4.md#r4--what-landed-and-what-shipped)
provides a control for reviewing the actual tagged result.

Trace the selected outcome through its landed revision and observed result
to RELEASES. Compare the published baseline, SemVer rationale, approved
members and evaluations with the exact tag, revision, publication and
CHANGELOG entry. Trace back from the entry to the criterion. Repair a false
claim against the actual release evidence and regenerate affected views.
Keep merged work awaiting a decision visible and outside approved membership.
For an unpublished project, require a finite first scope and rationale.
An empty published history is correct in that case.

### 4. Prove a reversible transfer (R10.2–4)

The [transfer inventory](../../src/gzlite/records/transfer.py), [reviewed plan](../../src/gzlite/records/plans.py)
and [recovery checks](../../src/gzlite/records/transactions.py) protect supplied
inputs. A source omitted from the inventory can still govern project work.

Compare the proposed transfer with the owners' inventory before writing.
Account for every approval and open item. Preserve local prose and identities.
Recover each published entry exactly once with its original date, order,
wording and retrievable archive link. Change a source after preview and reject
the stale plan.
Interrupt an apply, inspect recovery and preserve an intervening owner edit.
Reconcile the conflict, refresh the preview and repeat the clean-checkout
review. Keep prior owners in control until the reviewed transfer and checks
succeed. On upgrade, include existing managed records in the comparison.

## Rehearsal results

The [workflow check](../adoption-workflow.md#verify-workflow-adoption) reads a
section in the adoption record. Each owner supplies the source and proposed
disposition. The maintainer compares the list with the actual systems and
confirms its completeness in the adoption decision. The first automated
approval path uses an SSH-signed Git decision with an external list of trusted
maintainers. The parent commit fixes the exact inputs under review. The
decision commit can add only the approval. Other approval systems retain
their authority and need separate verification support.

On January 1 a disposable Lite copy contained the approved first increment,
other merged work and a draft changelog. The current scope had already
resolved the merged work. A later decision remained open. The first release
was unpublished. An inventory rehearsal preserving both tracked local edits
identified three missing Markdown files and six missing JSON sources. The
owner then committed updated evidence. Initialization in a new clean copy
stopped at the existing changelog, which requires a reviewed transfer. The
prior owners and draft remained in place.

The [invented controls](../../tests/test_adoption_review.py) select A while
keeping B outside scope. A false changelog association with B fails. Correcting
the entry restores A, and removing the tag blocks the publication claim.
A fresh clone verifies the signed decision. Another signer, an altered
inventory and unrelated PRD wording under the same ID block acceptance.
A stale preview and an intervening owner edit during recovery both blocked
writes. Recovery restored the original state after reconciliation.

**Outstanding.** The pilot needs an owner-reviewed transfer map, reconciliation
and an independent clean-checkout review. Repeat the two-outcome exercise with
a fresh reviewer. Confirm dates, order, wording, approvals, deferrals, archives
and owner text before accepting the transfer. The automated controls and local
inspection supply partial evidence. Heavy still needs qualification. The
proposed minor remains open.

The [Go R2 draft](../../ROADMAP.md#brownfield-workflow) at `54ffed7` proposes
opt-in Lite records. Share preservation, stale preview, history, resume and
recovery controls for review. Go owns its formats and adoption decision.
