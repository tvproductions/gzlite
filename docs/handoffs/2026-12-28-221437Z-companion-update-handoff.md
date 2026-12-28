# GZ Lite handoff · December 28, 2026

## Resume here

Recheck [issue #32](https://github.com/tvproductions/gzlite/issues/32) against
[ADR-0021 edition 1](../decisions/ADR-0021-001-enforce-python-settings-conformance.md)
and [ADR-0020 edition 1](../decisions/ADR-0020-001-require-typed-python-settings.md).
The maintainer flagged a failed Claude upgrade. The adopter
[records its exception](https://github.com/tvproductions/gz-mindload/blob/c7373f7acef42c82bf7e1e3a7555e4684f84b12a/AGENTS.md)
for a library with no runtime settings. It adopted the 0.31.1 template and
kept the verifier at 0.28.2. The issue was open without comments at this save.

Start with a read-only reproduction. Run the
[missing-settings test](../../tests/test_verification.py#L164) with
`uv run --locked python -m unittest discover -s tests -p test_verification.py -k test_no_settings_blocks_both_adopter_commands -v`.
It should pass because both CLI commands reject the missing file. Trace the
[file check](../../src/gzlite/verification_settings.py#L48) and loader requirement
to their owning decisions. Compare the proposed explicit exemption with the
default failure and conflicting declarations in the issue. Report which
obligations would change. Stop before implementation pending maintainer scope
and [approval of the exact decision edition](../engineering/architectural-decisions.md).
The dependency refresh and Git sync authorize neither a policy change nor an
edit to the adopter. Keep the [earlier design review](2026-12-28-111341Z-adopter-acceptance-handoff.md)
available as a separate work item.

## Maintenance checkpoint

At 22:14 UTC on December 28, `main` and fetched `origin/main` agreed at
`e9eda5c9393f9087c53e1ba216ae3bd773e7eae7`. The index was empty. Nine local
files covered the development bundle, two catalogs, OpenCode, three packaged
copies, the Python workflow guide and the [maintenance evidence](../evidence/2026-12-28-publisher-maintenance.md#december-28-companion-update).
This handoff accompanies those edits. Verify the commit that added it against
`origin/main` and its exact Actions run under the
[sync procedure](../engineering/verification-policy.md#starter-git-synchronization).

The [published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.31.1)
and version mirrors agree on 0.31.1. Routine maintenance stays unreleased
under the [version decision](../versioning.md#required-version-decision-procedure).
No target is pending. The independently published gz-skills 0.17.1 changes
dependency and release decisions. Both settings checks still apply.

## Verification and limits

Bundle and catalog checks, resource parity, installed distribution checks and
the three Python environment audits passed. Focused adoption, native host,
update, migration, release, history, policy and verification tests passed on
Windows. The verification module ran 40 tests with two skips. Windows skipped
29 update and CLI tests that require POSIX directory permissions. Check those
results in the Linux CI run for the handoff commit.

The published 0.31.1 catalog selects gz-skills 0.17.0. Fresh Codex probes
verified that selection. Claude validated the 0.17.1 source and catalog, but
project-local installation and discovery on Windows remain open. Check the
project path and revision before attributing any installed entry to this checkout.
Native activation and publication require separate authority. Follow the
[resume procedure](../engineering/verification-policy.md#handoff-and-resume).
