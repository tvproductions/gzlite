# Verified lite continuation implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task by task.

**Goal:** Prove that a fresh lite session can resume the same continuation and revision that a handoff saved.

**Architecture:** Resolve the project-owned selector in `WORK.md` under the existing records guard. Update the selected source and its view through the existing journal. The installed CLI returns the verified identity, revision and narrative for the agent to use.

**Tech stack:** Installed `gzlite` CLI, managed CPython 3.14.11, standard library, Git and unittest.

**Feature scope** [Verified lite continuation](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md#selected-0210-addition--verified-lite-continuation)

**Architectural decision** [ADR-0013 edition 2](../../decisions/ADR-0013-002-verify-the-live-lite-continuation.md) governs target selection, the local save transaction and recovery.

## Global constraints

- Keep the 12 managed paths, existing sidecar schema and existing behavior of `records check` for projects without a selector. Apply the approved [lite records authority](../../decisions/ADR-0005-003-own-lite-management-records-in-the-starter.md).
- Use an explicitly selected lite project, invented fixtures and the existing safety, profile, provenance and recovery checks. Stop on competing authority, pending recovery and missing or ambiguous selection.
- Keep bare handoff local. An explicitly named checkpoint is invocation-scoped. Adoption, Git sync, native activation and release publication follow their existing authorities.
- Use the [selected minor scope](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md#selected-0210-scope--dependency-maintenance-and-handoff-routing). Development mirrors stay on 0.20.2 until the release commit.

## Review focus

- A prose target is editable. Save changes only the marked section body, preserves CRLF where present and leaves surrounding bytes intact.
- Missing, repeated or split markers leave the selection pending. Dated checkpoints stay untouched.
- A second writer or a direct edit between resume and save invalidates the observed revision.
- An edited generated view or an interrupted two-file update blocks resume until the issue is resolved through records recovery or reconciliation.
- A Git branch or HEAD change warns the next session to recheck facts and authority. Detached and unborn Git states remain representable.

## Task 1. Installed prose round trip

**Files:** Add `src/gzlite/records/continuation.py` for selection, revision and candidate construction. Update `src/gzlite/records/commands.py` for CLI registration and dispatch under its existing guard. Extend `src/gzlite/records/transactions.py` to accept `continuation` as a journal operation. Add `tests/test_records_continuation.py`.

**Public interface:**

```text
gzlite records resume --project ROOT [--governing-ref REF]
gzlite records handoff --project ROOT [--governing-ref REF] --expect-target ID --expect-revision sha256:HEX --message-file FILE
```

`resume` is the inspect operation and can also read an existing continuation before any managed handoff. Both commands output one JSON object with `target`, `source` (the project-relative file path), `revision`, `continuation`, `saved_git`, `current_git` and `git_drift`. `saved_git` is null for prose or structured notes without a managed save. `git_drift` is null when no saved state exists and otherwise reports a branch or HEAD difference. Git state records the symbolic branch and commit, using null for a detached branch or unborn HEAD respectively. The UTF-8 message file supplies the next action or blocker and relevant links. Save captures observed Git state and stores it in a versioned Markdown comment at the beginning of the selected content. The result returns the narrative separately from that comment.

Select the source using the single standalone comment `<!-- gzlite: continuation prose next-step -->` outside the generated region. Use `<!-- gzlite: continuation-begin next-step -->` and `<!-- gzlite: continuation-end next-step -->` around the body of an existing prose section. Prose identifiers use `[a-z][a-z0-9-]{0,63}` and execution identifiers use the published records ID grammar. Replace only the bytes within those boundaries and reject a payload containing reserved continuation or generated-region marker lines.

- [ ] Write `test_prose_round_trip_preserves_surrounding_bytes`. Initialize an invented lite checkout with an empty execution sidecar, `prose:next-step` selected and a dated checkpoint. Inspect, save `Review the reading list\n`, and resume from a fresh CLI process. Assert equal saved and resumed target, revision and narrative, differing old and new revisions, unchanged surrounding CRLF bytes, and unchanged Git refs, index, checkpoint and sidecars.
- [ ] Run `uv run --locked python -m unittest discover -s tests -p test_records_continuation.py -v` and confirm the command is initially unavailable.
- [ ] Implement the CLI and prose resolver. Reuse records validation and the generated-region boundary, matching valid markers on full standalone lines by exact ID. Hash a deterministic encoding of target identity and exact starting `WORK.md` bytes. While holding the guard, compare the supplied target and revision, build and validate the candidate, apply it through the existing journal and resolve the saved content by reading it back from disk. Keep the error behavior of existing records commands.
- [ ] Add cases in `test_invalid_selection_does_not_fall_back` for missing or repeated selectors, a selector inside the generated view, repeated target markers and boundary pairs split by the generated region. Assert exit 1, unchanged repository files and no checkpoint selection. Exercise a blank or reserved-marker payload and require the same preservation.
- [ ] Run both `uv run --locked python -m unittest discover -s tests -p 'test_records*.py' -v` and scoped Ruff and ty. Review the task diff and commit on `main` with normal hooks.

## Task 2. Stale writers, structured entries and recovery

**Files:** Extend the continuation resolver, its CLI tests and `tests/test_records_transactions.py`. Reuse `src/gzlite/records/views.py` for generated work output.

The structured selector is `<!-- gzlite: continuation execution E-READ -->`. Resolve the execution record by exact ID in the validated work sidecar and use `execution:E-READ` as the report identity. The revision binds the identity and exact bytes of both `WORK.md` and `work.json`. The only structured edit is the selected execution's existing `continuation` field. Reparse and validate the changed sidecars before rendering. Apply sidecar and view in the same transaction.

- [ ] Add `test_stale_writer_leaves_first_save_intact` for two processes using the same observation and for a direct intervening edit. Require a conflict before activation, exact preservation of the winning or independently edited bytes, and unchanged unrelated files. Add `test_resume_reports_git_drift_without_writing` for branch and commit changes, plus the null detached and unborn cases.
- [ ] Add `test_execution_round_trip_updates_source_and_view` using an invented valid execution with its outcome, plan, approval and task. Assert a fresh resume reports the saved identity and revision, the view matches the sidecar, and unselected entries are preserved. Require a stale or independently edited generated view to block before writing.
- [ ] Add `test_interrupted_continuation_save_is_recoverable`. Reach an interruption after the first participant changes in the structured save. Require resume to report pending recovery, a digest-bound `records recover` apply to restore the original source and view, and the same handoff to succeed after retry. Keep the existing journal's independent-edit conflict behavior.
- [ ] Confirm new cases fail against the earlier implementation. Implement the structured adapter and Git drift reporting to satisfy them, using the same readback and guard as prose. Run the records suite, scoped Ruff and ty, then review and commit on `main`.

## Task 3. Adopt and verify the release candidate

**Files:** Update `docs/adoption-workflow.md`, `docs/engineering/verification-policy.md`, `templates/AGENTS-gzlite.MD`, its packaged mirror and the unreleased changelog. Use the roadmap entry for delivery status and links to evidence.

- [ ] Document reviewed opt-in through initialization or reconciliation of `WORK.md`. Show both selector forms, locate their owning data, and give the inspect, save, resume and recovery commands. Explicit checkpoint requests follow the existing project guidance. An adopted selector error is a stop. Resume rechecks live state and authority. The handoff workflow uses the saved source and never infers sync permission from its existence.
- [ ] Regenerate with `uv run --locked python tools/package_resources.py` and check with `uv run --locked python tools/package_resources.py --check`. Test the instructions fragment at adoption and from the installed wheel.
- [ ] Qualify bare handoff, fresh resume and explicit checkpoint routing against gz-skills 0.16.0 at `cc58fd8f50b456f5ea2dca385a3d78147f8fd4f5`. Confirm the installed workflow uses the selected live target, blocks an invalid selection and leaves bare handoff local under this project's policy. Preserve default native bindings and document actually exercised hosts.
- [ ] Run the [starter checkout gates](../../engineering/verification-policy.md#starter-checkout-gates) and applicable [release analysis](../../engineering/python.md#adoptionrelease-analysis-and-on-demand-hygiene). Run `uv run --locked python tools/verify_records_installation.py --wheel <candidate-wheel>` with the exact wheel. Use the existing macOS ARM64 and Windows x64 records qualification scope and record exact input revisions, digests and any unverified host. Leave cognitive **DEFERRED / measurement UNKNOWN** and Backplane disabled.
- [ ] Close the selected scope and verify mirrors, provenance and exact-candidate CI through the [release procedure](../../versioning.md#preparing-and-publishing-a-release). Record approval, acceptance, Git synchronization and publication as distinct facts in their owning records.
