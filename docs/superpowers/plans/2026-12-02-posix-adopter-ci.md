# POSIX adopter CI implementation plan

Use Superpowers executing-plans for this change.

**Goal** Deliver a macOS/Linux verification recipe for single-project CPython 3.14 adopters.

**Architecture** Package both complete recipes. The canonical workflow's job IDs select
the recipe and the verifier compares the normalized document against that recipe.

**Tech stack** Managed CPython 3.14.10, locked uv, unittest and GitHub Actions.

[Approved decision](../../decisions/ADR-0010-001-support-a-posix-adopter-ci-recipe.md)

- [x] Add the POSIX YAML resource with the official macOS ARM64 and Linux x64
  archive digests. Add a public CLI test accepting both recipes and rejecting
  a wrong runner, mixed job set, modified exact-SHA check, invalid digest
  or gate suppression. Run the tests before changing the validator.
- [x] Keep the existing editable fields and full workflow comparison. Select
  the reference by exact job IDs and run the CLI regression tests again.
- [x] Add a public freshen test with a project-owned workflow, confirm the
  original message fails it, and update the diagnostic and adoption guidance.
  Check that freshen preserves the project workflow and writes no canonical file.
- [x] Exercise both recipes from the built wheel, update the release
  scope and version mirrors, and run the full checkout and distribution gates.
- [x] Qualify the POSIX recipe on actual hosted macOS and Linux, capturing the
  exact-event passing gate and visible failure.

## Local verification — December 2, 2026

The CLI initially rejected the macOS/Linux recipe, and the `freshen` fixture
initially received the old message. Both regressions pass with the updated
implementation. The four locked hooks, bundle and catalog validation, release
history and resource parity, wheel and source build, and verification from the
isolated installed wheel passed. Both downloaded uv archives matched the
official 0.13.12 release asset digests. The macOS executable reported 0.13.12
locally and the Linux archive contained an executable x64 ELF binary.
[Official uv release](https://github.com/astral-sh/uv/releases/tag/0.13.12)

Fresh publisher Codex discovery during implementation did not expose the
selected repository skills. The existing native-host and disabled Backplane
limits still apply.

## Hosted qualification — December 2, 2026

Both jobs passed for private fixture event
`e6639518a95cbf3cf7b7e7416165c623687b9226`. The canonical workflow was copied
byte for byte from GZ Lite candidate `9469536b366336f9b9bd83f2f07aa82be2ec1504`.
The private fixture installed the wheel built from a Git archive of that
candidate. Wheel SHA-256:
`1ec14fbb584e6c14c70c82d0eac3942d2c6c65e4e3eda5f4b16a14b0d7fb35e8`.
Fixture lock SHA-256:
`ba3ba81dcf2d5167df8cd23a9dbb2e1dac3e7f9825a035df0c80c229b3f7d9fe`.
[Private hosted run](https://github.com/ahuimanu/gz-starter-bootstrap-qualification-20261121/actions/runs/46859652698)

The authenticated checkout matched the push event SHA on macOS ARM64 and Ubuntu
x64. Each job verified its uv archive, ran uv 0.13.12 and managed CPython
3.14.10, passed two adopter tests, and passed all four pre-commit checks. The
negative control asserted that the same installed verifier exited 1 and
preserved a reached failing assertion in a disposable subfixture. Both jobs
passed without a deliberately failing workflow run.

The initial push omitted the wheel because uv generated an ignore file in the
output directory. Both jobs reached locked sync and failed because the wheel
was missing. The follow-up added only the wheel and reran the unchanged workflow.
[Initial private run](https://github.com/ahuimanu/gz-starter-bootstrap-qualification-20261121/actions/runs/46859575680)

Hosted qualification exercised a push event in the private fixture. The GZ
Lite candidate remains local and unpublished. Framewright's verifier migration
depends on a separately released version.

## Framewright hosted CI — December 2, 2026

Framewright's project-owned workflow was the only file in commit
`ebc2de3a231e2fbf188a6f3759bb1a3d4aab3135`, pushed to `main`. Both Python
gates and the Ubuntu synthetic render passed for that exact push SHA. The
original Ubuntu Python job stalled at FFmpeg installation and passed when
rerun on the same push event. The six unrelated Framewright edits stayed
local. [Framewright push run](https://github.com/tvproductions/framewright/actions/runs/46859329268)
