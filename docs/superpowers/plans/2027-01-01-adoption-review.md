# Adoption review implementation plan

> **For agentic workers:** Use superpowers:executing-plans or superpowers:subagent-driven-development for the selected execution method. Track each task below.

**Goal:** Let a maintainer reproduce the adoption decision from a clean checkout on first adoption and upgrade.

**Architecture:** Add a read-only `gzlite adoption check --project . --review <path>` command. Read a marked review section in the project's existing adoption record. Resolve references to project-owned facts at the reviewed commit and compare them with the live checkout. Leave the decision and transfer of authority with the maintainer.

**Tech stack:** Managed Python 3.14.11, locked uv, Git, unittest and the existing Lite records package.

**Spec:** [Approved design and four criteria](../../requirements/brownfield-adoption.md#adoption-decision)

## Review decisions

The maintainer agreed to bind the approval to the reviewed revision and to
confirm the entire owner inventory before transfer. The first reader uses
Git SSH approval evidence with independent maintainer principals. The
signed child of the reviewed commit can change only the decision. A project
using another approval process keeps its current owner during qualification.


## Global constraints

- Keep ordinary `verify` and `records check` usable during repair. Keep existing formats, approvals and continuation selectors.
- Preserve project files, settings, native activation and Git state. Heavy stays incomplete until qualified and explicitly activated.
- Use invented public examples. Keep the pilot's sources and local edits private.
- Run each named case with `uv run --locked python -m unittest tests.test_adoption_review.AdoptionReviewTests.<method>` before and after its change. Use the maintainer's testing table.

## 1. Report ownership and record gaps

- [x] Verified empty collections, missing selection, Heavy, absent evidence, disputed ownership, dirty inputs and project preservation.
- [x] Run the case and confirm the CLI lacks the command.
- [x] Register the command in `src/gzlite/cli.py`. In `src/gzlite/adoption_review.py` read the explicit profile and the review's owner inventory and dispositions. Refactor `src/gzlite/records/commands.py` to share tracked validation and return the checked snapshot. Resolve each owner conflict before allowing review.
- [x] Rerun the case and check that setup still permits empty collections.

## 2. Follow one criterion through resume and release

- [x] Checked selected A, unrelated criteria, a false B shipment, corrected history and a missing tag. Selector ambiguity follows the existing continuation checks.
- [x] Run the case and observe the missing trace.
- [x] In `src/gzlite/adoption_trace.py`, use the validated snapshot, pinned sources and `records.continuation.resolve` to report the governing PRD, selection, next action, evidence and outstanding decisions. Check the selected or published scope, baseline, rationale, work links and publication revision. Compare the resolved tag with the approved revision and entry membership. Leave ambiguous delivery for human review.
- [x] Rerun the case. Confirm B remains visible and drafts stay out of published history.

## 3. Recognize a maintainer decision

- [x] Add `test_acceptance_follows_the_reviewed_revision`. Cover unsigned evidence, a committed approval, an unrelated approval, altered inputs, a rejected transfer and a later commit containing only the decision.
- [x] Run the case and verify that passing file checks alone cannot satisfy it.
- [x] In `adoption_review.py`, bind the decision to the reviewed commit, owner, evidence and transfer dispositions. Compare the reviewed inputs with the current tracked files. Allow a subsequent decision that records the reviewed commit without changing those inputs. Report incomplete for conflicting or stale evidence, ready for review for complete unsigned evidence and accepted for a matching decision. Return a distinct pending status for ready so automation cannot mistake it for acceptance.
- [x] Rerun the case and confirm a fresh checkout reproduces the decision. Document the exact review section and results in `docs/adoption-workflow.md`. Link the required first-adoption and upgrade step in `docs/adoption-0.5.md` and `templates/AGENTS-gzlite.MD`. Regenerate and verify wheel resources for mirrored edits.

## 4. Rehearse transfer and recovery

- [x] Reproduced preview drift and interrupted recovery with an owner edit. Reused the existing archived changelog control.
- [x] Run the case. Reuse the existing transfer and recovery commands. Resolve observed gaps and repeat the case after correction.
- [x] Recheck the pilot checkout. Preserve its local edits in an isolated disposable copy. Compare owner inventory, approvals, release dates, order, wording, archive references and open work before and after rehearsal.
- [x] Have a fresh reviewer recover A and B from the copy, reject B's false shipment and repeat after reconciliation. Record the revision, failed controls and remaining gaps in the existing review. Use invented examples for public evidence.

## Evidence and limitations

Six focused adoption cases passed. The empty tracked control and archived
history exercise passed separately. Changed-file Ruff and ty, resource
verification and bundle validation passed. The signed clone used an invented
maintainer and an ephemeral test key. The pilot remains incomplete.

The [owning review](../../requirements/brownfield-adoption.md#rehearsal-results)
records the checkout results. The [independent rehearsal](../../requirements/brownfield-adoption.md#after-the-first-publication)
covered shipment and resumption. The initial session checked the
decision, criterion, publication, recovery and Heavy controls locally. A
duplicate criterion ID with changed wording reached review during inspection.
The focused regression now requires the pinned statement alongside its ID.
Existing archived-history coverage supplies the publication control. The
new recovery exercise uses local prose in a separate owner file.

## Review focus

Check silent Heavy fallback, a readable but unrelated criterion, a merged change falsely described as shipped, a decision made stale by an edit and recovery over an intervening owner change. Each has a negative control above.
