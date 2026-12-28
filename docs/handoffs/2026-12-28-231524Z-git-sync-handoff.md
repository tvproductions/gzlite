# GZ Lite handoff · December 28, 2026 at 23:15 UTC

## Resume with the missing settings case

Recheck [issue #32](https://github.com/tvproductions/gzlite/issues/32). It was
open without comments at this checkpoint. The [previous handoff](2026-12-28-221437Z-companion-update-handoff.md)
records the adopter's upgrade failure. Run this focused test from the repo root.

```powershell
uv run --locked python -m unittest discover -s tests -p test_verification.py -k test_no_settings_blocks_both_adopter_commands -v
```

Expect [the test](../../tests/test_verification.py#L164) to pass because both
commands reject a missing `settings.json`. Compare the proposed exemption with
the [file check](../../src/gzlite/verification_settings.py#L48),
[ADR-0020](../decisions/ADR-0020-001-require-typed-python-settings.md) and
[ADR-0021](../decisions/ADR-0021-001-enforce-python-settings-conformance.md).
Report how the default and conflicting declarations would behave. Stop before
implementation for maintainer scope and [exact edition approval](../engineering/architectural-decisions.md).
The user requested a handoff and Git sync. The reproduction remains outstanding.

## Git and release state

Before this save, local `main`, its tracking ref and GitHub agreed at
`f8db5605a3b9f2173cf804dbb5a92834c09ae726`. The index and worktree were clean.
[CI passed](https://github.com/tvproductions/gzlite/actions/runs/52402555021)
after [PR #34](https://github.com/tvproductions/gzlite/pull/34) added adopter
documentation requirements and [PR #35](https://github.com/tvproductions/gzlite/pull/35)
corrected the manpage comparison. [Issue #33](https://github.com/tvproductions/gzlite/issues/33)
remained open. PR #34 proposes 0.32.0 for the new adopter requirement.
The maintainer still owns scope selection. The [published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.31.1)
is 0.31.1. Check the commit adding this file and its exact Actions run under
the [sync procedure](../engineering/verification-policy.md#starter-git-synchronization).

## Codex skill lookup

On Windows, fresh Codex CLI 0.180.0 probes found Git Sync, dependency updates,
Using Superpowers and GZ Lite Update in the selected `gzlite-0-31-1` catalog
at the root and in `src/`. The outside control exposed none of those four.
The user config checksum matched before and after the probes.

The automatic list omitted Git Sync. The installed gz-skills 0.17.0 policy
sets `allow_implicit_invocation: false`. After an explicit request, read
`gzs-git-sync/SKILL.md` alongside the selected router and follow the
[project workflow](../engineering/verification-policy.md#handoff-and-resume).
The [development bundle](../../bundle.json) pins 0.17.1 separately.
The user reported friction during sync. These observations explain the list
difference. Broader performance symptoms remain unverified.
