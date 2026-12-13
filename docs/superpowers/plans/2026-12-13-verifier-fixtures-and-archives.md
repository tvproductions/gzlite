# Verifier fixtures and archives implementation plan

> **For agentic workers:** Use superpowers:executing-plans or superpowers:subagent-driven-development. Use checkboxes to track each step.

**Goal** — Verify the single-project adopter reported in #30 with its fixture and archive intact.

**Architecture** — The verifier reads exact paths from the existing root settings and passes them to the two artifact checks. The file inventory and unittest runner keep their current inputs.

**Tools** — Locked uv, CPython 3.14.11, unittest, Ruff, ty.

**Design** — [Verifier fixtures and archives](../specs/2026-12-13-verifier-fixtures-and-archives-design.md)

## Global constraints

Use invented fixtures, preserve ordinary and legacy verifier settings, keep
the publisher's normal hooks, and retain the published 0.22.0 version mirrors
until release preparation. Leave the pending Codex rebind out of this change.

## Review focus

- Archived files remain valid targets for links from active docs.
- In-page archive fragments and active cross-file links still fail when broken.
- Selected manifests still parse and declare a named project or uv workspace.
- Settings reject missing, duplicate, wildcard and repository-root targets.
- The declarations leave fixture tests in the test runner's accounting.

### Task 1 — Support two explicit artifact declarations

- [x] Extend `tests/test_verification.py` with CLI successes for a standalone
  fixture project, a nested uv workspace, and a relocated archive. Exercise the
  negative cases in Review focus,
  including another manifest with `[tool.ty]` and an archived package README.
- [x] Run the new cases with `uv run --locked python -m unittest discover -s tests -p test_verification.py -k declared`.
  Expect failures on the unsupported settings before changing implementation.
- [x] In `verification.py`, extract the two path lists before checking unittest
  settings. In `verification_artifacts.py`, validate inventory membership,
  eligible file kinds and project or workspace structure. Pass the declarations only to
  the artifact rules they affect. Keep source, trigger and test inputs intact.
- [x] Run full verifier and discovery tests with `uv run --locked python -m unittest discover -s tests -p 'test_verification*.py'`.
  Expect success with only platform skips.
- [x] Document the settings in `docs/engineering/verification-policy.md`, add
  an unreleased changelog entry, and record #30 in the existing `ROADMAP.md`.
- [x] Validate the bundle, build from source, and verify the installed wheel.
  Review the result against the design. The `main` commit runs the normal
  hooks, including the full unittest suite for this set of files.

Independent review found that placing the installed fixture inside `tests/`
masked the existing missing-test-directory probe. The installed fixture lives
under `fixtures/` and continues to exercise the probe. The tests also check
an invalid link from active Markdown into an archived file.
