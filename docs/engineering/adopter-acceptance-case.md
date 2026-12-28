# Is Parcel Count ready to prepare its first release?

**Design exercise · December 28, 2026.** Parcel Count is an invented Python
CLI. In the control, its maintainer can trace both selected requirements to
installed behavior and the exact decision that governs the change. Remove
the release scope and adoption still passes, but the maintainer can no longer
tell what would ship. The report must explain that difference.

All adopter names, approvals and observations below are simulated. The
[verifier probe](#what-the-current-tools-establish) separately records real
command results. This case proposes a read-only view of existing records.
It adds no CLI, schema, lifecycle, approval or GZ Lite release target.

Parcel Count uses GZ Lite's full governance. The review asks whether its
records support each claim. For an existing project, the adopting agent can
inspect that project's constraints and offer a best-effort migration plan
to reach the shipped baseline. Migration planning is outside this exercise.

## Inputs for the control

Treat the following excerpts as the fictional checkout's existing records.
Short labels stand for immutable fixture inputs. A real review follows each
reference to the full revision, artifact digest and applicable host.

| Source | What the reviewer finds |
| --- | --- |
| Project history and release inventory | No prior product tag or published release. Clean candidate C1, lock L1, settings S1 and wheel W1 built from C1. The adoption record resolves the starter separately to published GZ Lite v0.31.1 and its peeled commit. |
| `.gz-skills/settings.json` | `{"schema_version":1,"profile":"lite"}`. The live continuation and tracked lite records reconcile. Product settings live separately in `settings.json`. |
| Roadmap and release record R1 | **Parcel Count 0.1.0** is the first usable increment. A packing clerk can total one local UTF-8 file of nonnegative decimal counts, one per line. Include only W-01 and W-02. Exclude CSV, network input and file writes. Accept when both criteria below pass on the installed wheel. |
| W-01 → REQ-01 / AC-01 | Sum the counts. For input `2\n3\n`, exit 0, write exactly `5\n` on stdout and leave stderr empty. W1 run T1 records all three observations. |
| W-02 → REQ-02 / AC-02 | Reject a negative count without printing a partial total. For `2\n-1\n`, exit 2, leave stdout empty and write `invalid count at line 2\n` on stderr. W1 run T2 records all three observations. |
| Project decisions and review | Both items reuse **ADR-0001 edition 1**, the approved local-only input boundary. W-02 also depends on **ADR-0002 edition 2**, the new decision to validate the whole stream before emitting output. The fictional operator's separate reviews D1 and D2 explicitly approve those exact texts before dependent work. T1 and T2 confirm behavior. |
| Release review | The operator selected R1 and linked both outcomes, their requirements, the decision reviews and the candidate checks. The wheel and sdist inventories, adopter impact, rollback and first-install instructions match C1. Publication is outstanding. |

Follow the milestone through the selected work to each criterion and its
observed result. In a structured lite checkout, use the
[owning records](../adoption-workflow.md#adopt-the-lite-management-records)
for those links. In heavy, use the project's selected authorities and require
separate evidence of workflow readiness. Keep approval in the
[identified ADR edition](architectural-decisions.md#keep-the-decision-and-its-approval-together).
The operator judges whether the requirements describe the right product.

## Read-only report for C1

| Question | Finding | Evidence and limits |
| --- | --- | --- |
| Which lane? | **PASS · lite** | Explicit selection and usable project records. Heavy tooling is outside the selected lane. |
| Are managed files current? | **PASS** | M1 records the exact starter source, reviewed file comparison and clean managed status at C1. |
| Does Python conform? | **PASS within the fixture** | P1 covers the applicable [A01–A19 checks](astral-acceptance.md#requirement-and-evidence-matrix) below for C1/L1/S1/W1. |
| Did the selected host load the skills? | **PASS within the fixture** | H1 records fresh Codex discovery and invocation on the sole claimed macOS host, with exact revisions at root and under `src/`, an unchanged outside control and unchanged user settings. |
| Can adoption be accepted? | **Yes for the declared scope** | The lane, configuration, Python and host findings all have current evidence. |
| Is 0.1.0 eligible for preparation? | **Yes, unpublished** | R1 resolves both criteria, T1 and T2 match W1, D1 and D2 match the required editions. No major PRD is due. The report grants no publish authority. |

P1 represents the following observations in the project's existing
[acceptance record](astral-acceptance.md#record-the-result-and-close-reconciliation).
The row groups abbreviate this example. Keep individual findings inspectable.

| Rows | Observations in P1 |
| --- | --- |
| A01–A06 | Clean C1, rollback to the pre-adoption tree, installed `src/` entry point, pure Python uv_build, checked tool sources and managed CPython 3.14.11. The registered Pydantic Settings loader accepts S1 and rejects an invalid limit before processing input. |
| A07–A10 | Exact locked sync, Ruff check and format, ty, installed hook and complete unittest run on C1 in CI. Runtime declarations match the wheel and reviewed public registry sources. |
| A11–A12 | Source-independent build, checked sdist and wheel inventories, T1 and T2 outside the checkout in a clean runtime environment. |
| A13–A17 | **N/A** individually. No library API, workspace, special source, separate deployment or native build, or exported lock or standalone script consumer, respectively. W1 still requires installed tests. |
| A18–A19 | Deeper analysis includes a qualified cognitive run at maximum 12 against 15, reviewed findings, naming checks, deliberate failure controls and installed direct dependency checks. No open departure in the control. |

## Replay one change at a time

Start each row from C1. Change only the named input. Cover the last three
columns and independently trace the altered record
to each decision before comparing the result. Keep observed checks visible.
Report the affected record, expected and observed values, and the evidence
that would close the gap.
An adoption blocker also blocks release. A release-only gap leaves the
adoption findings intact.

| Case | Change to the source | Finding and next evidence | Adoption | Release preparation |
| --- | --- | --- | --- | --- |
| C | Keep the control | Both paths resolve to passing installed checks and exact approvals. | Pass | Eligible |
| S | Remove R1's selected scope. Keep the version and passing tests. | **Missing** scope. Recover the bounded selection from its owner. | Pass | Blocked |
| X | Remove the exclusions from R1. | **Missing** boundary. State which inputs and effects are outside this release. | Pass | Blocked |
| R | Point W-02 to REQ-404 while T2 still passes. | **Unresolved** W-02 → REQ-404. Repair the link or resolve the requirement with the owner. A similar title cannot establish identity. | Pass | Blocked |
| K | Replace AC-02 with “handle errors well”. | **Unmeasurable** criterion. Specify exit status and both output streams before crediting T2. | Pass | Blocked |
| D | D2 explicitly approves ADR-0002 edition 1 only. The work cites edition 2. | **Approval gap** for edition 2. Retain D1 and the edition 1 history. Hold W-02 for separate human approval of the exact text. W-01 can proceed. | Pass | Blocked |
| L | Remove the profile file or set its profile to null. | **Pending** lane. Keep M1, P1 and H1 visible. The operator must select a lane and review its obligations. | Pending | Blocked |
| H | Select heavy with no readiness or transfer evidence. | **Unknown** heavy readiness. Show the selection and missing component proof. Preserve existing authorities and disabled Backplane state. | Pending | Blocked |
| M | M1 records an edited managed file against the selected source. | **Failed** comparison. Review the diff and obtain a clean comparison. Preserve the edit. | Blocked | Blocked |
| N | Remove H1 but retain the installed catalog. | **Unknown · missing** fresh discovery. Obtain a fresh session and outside control for the selected revisions. | Pending | Blocked |
| F | W1 emits a partial total on negative input. | **Failed** A12 and AC-02. T2 observed stdout `2\n` where it must be empty. Fix and repeat affected checks. | Blocked | Blocked |
| T | Supply only an A12 receipt for W0 while reviewing W1. | **Unknown · stale** installed evidence. Retain the W0 result and repeat against W1. | Pending | Blocked |
| I | Inspect A14 in the single-package control. | **N/A** because there are no workspace members. A missing workspace test has no effect here. | Pass | Eligible |

### Check two gaps together

Combine N and D. A reviewer should see **two actions** even though either
one holds the release. The host owner must supply H1. The decision owner
must resolve the edition 2 gap before W-02 can proceed. Restoring H1 alone
returns adoption to PASS and leaves preparation blocked by D. Supplying the
exact approval alone leaves discovery unknown. A later approval cannot
retroactively authorize dependent work. Restore the original pre-work review
and H1 to recover the control.

## A later major for the same product

Reset to an independent snapshot with Parcel Count 0.9.0 published. Its
maintainer selects 1.0.0 to stabilize the two existing CLI outcomes. All
applicable candidate checks now refer to C2 and W2, including fresh runs
of AC-01 and AC-02. The approved decisions still apply. The product owner
requires a stable exit-code contract and excludes CSV, network and file writes.

| Selected 1.0.0 scope | Review outcome |
| --- | --- |
| No PRD link or a link to the 0.1.0 brief | Block preparation. A passing initial scope cannot substitute for the [new major PRD](../versioning.md#classify-compatibility-within-the-selected-scope). |
| A document retitled “Parcel Count 1.0.0 PRD” with generic goals and no acceptance | Block preparation. Identify missing outcomes, resolved requirements, exclusions, measurable criteria and product-owner acceptance. |
| Newly written Parcel Count 1.0.0 PRD P2, accepted by the fictional owner for this edition | Eligible for preparation. P2 commits to REQ-01 and REQ-02 as the stable file interface, carries the stated exclusions, requires both exit codes and byte-exact streams on W2, and preserves the 0.9.0 inputs without migration. The selected scope links P2 and both passing runs. |

Changing the proposed version alone cannot satisfy these cases. The
[publisher's tagged PRD guard](release-guards.md) checks its own release
tree. An adopter's decision belongs to its own release authority.

## What the current tools establish

### Replay the verifier boundary

1. Create a disposable checkout using the setup in the linked verifier test.
   Keep its valid application settings, lock, registered loader and hook.
   Add a single discovered unittest asserting that the sum of 2 and 3 is 5.
   Leave the work profile absent.
2. Run the fixture's full verifier once with no release scope. Repeat with
   a roadmap selecting a nonexistent requirement. Then replace that reference
   with an existing requirement and an edition 2 decision reference. Provide
   only an edition 1 approval note. Use ordinary Markdown for these probes.
3. As a negative control, set the product limit to zero and rerun. Compare the
   exit status and diagnostic at each step. Ignore interpreter caches when
   comparing the disposable project's source files.

On December 28, a disposable [verification fixture](../../tests/test_verification.py)
used a real settings loader and one passing unittest for a sum. With the
lane absent, `gzlite verify --project .` exited 0 without scope, then 0 with
a roadmap referring to an unresolved ID, then 0 with a requirement and a reference
to edition 2 alongside only an edition 1 approval note. Changing the runtime
limit from 2 to 0 produced exit 1 at settings validation. These observations
explain why the proposed report needs separate release and adoption findings.
The probe left the fixture's source files unchanged on each invocation. It
exercised the verification command alone. A structured lite record with a
dangling reference may already fail its own [record check](../../src/gzlite/records/schema.py).
Keep that diagnostic and its source when reviewing the release. All Parcel
Count results above are expected readings of invented records.

The [December consultation](../evidence/2026-12-11-gzlite-consultation-verification-and-proposals.md)
predates the history backfill and publisher PRD guard. The recovered snapshots
help identify managed inputs. Neither they nor a passing tagged release check
resolve Parcel Count's requirements or supply its approvals. The live lite
continuation stays under [ADR-0013 edition 2](../decisions/ADR-0013-002-verify-the-live-lite-continuation.md).
The proposed standalone continuation in ADR-0014 remains a draft.

For a read-only replay, compare the checkout inventory and file contents
before and after inspection. Require unchanged records, settings, generated
views, plugin state and Git refs. A missing input stays visible. Never repair,
choose a profile, render records, activate plugins or publish during inspection.

The [Go parity guide](https://github.com/tvproductions/gzglite/blob/546979089b40a1452fdd2a54efd396a574793388/docs/feature-parity.md)
and [Go baseline commands](https://github.com/tvproductions/gzglite/blob/546979089b40a1452fdd2a54efd396a574793388/internal/cli/baseline.go)
were compared with the [previous review](https://github.com/tvproductions/gzglite/tree/48b78603fb619ee22e9432826cf1ff1e1bdf2df8).
Both tiers should preserve adopter records and distinguish inspected files
from execution results. Python's A01–A19 checks stay language-specific. The
combined report is a proposal, with Go qualification deferred.
