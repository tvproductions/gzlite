---
id: ADR-0022
title: Declare the absence of runtime settings at the adopter verification boundary
revision: 1
state:
decision_date:
revision_date: 2026-12-28
approved_by:
approved_revision:
approval_ref:
---

# Projects without runtime settings — proposal, edition 1

## Scope and context

[Issue #32](https://github.com/tvproductions/gzlite/issues/32) describes a
library and CLI whose inputs are arguments and flags. The current
[requirements 1 and 7](../../requirements/2026-12-20-mandatory-python-settings.md)
force such projects to invent a file, dependency and loader solely for verification.

## Alternatives

Requiring a loader everywhere gives a uniform check but a dummy loader proves
nothing about product behavior. Inferring an exemption from a missing file
would also excuse an accidental deletion. An explicit declaration lets the
project owner make a reviewable claim that the verifier cannot infer from source.

## Decision and rationale

For Python adopters in either lane, allow `runtime_settings = "none"` in the
root `[tool.gzlite.verify]` table only when the entire verified project has
no operator-managed runtime settings. Ordinary function arguments and
per-invocation flags alone qualify. A library or plugin receiving validated
settings from a consumer or host still has a configuration boundary. A
workspace with any configuring member cannot claim the exemption.

Both `gzl verify` and `gzl runtime-settings verify` must resolve this declaration
before looking for a file, at bootstrap and after implementation. Reject any
other explicit value or simultaneous `settings_check`, `settings_file` or
`settings_package` declaration. With a valid exemption report “settings not
applicable” and skip only the settings file, Pydantic dependency and loader
checks. Full verification still enforces its ordinary project, lock and test
requirements. Omission retains the current gate. The publisher always loads
and validates its own settings.

This exception would supersede only the universal adopter applicability of
[ADR-0020](../../decisions/ADR-0020-001-require-typed-python-settings.md) and
[ADR-0021](../../decisions/ADR-0021-001-enforce-python-settings-conformance.md),
both edition 1. [ADR-0002 edition 2](../../decisions/ADR-0002-002-runtime-configuration-boundary.md)
continues to govern configuration ownership and deployment.

## Consequences and confirmation

Reviewers must check the declaration against actual inputs. Remove it in the
same change that introduces the first setting and verify the real loader.
Exercise both commands with omitted, invalid, conflicting and valid declarations,
including a failing product test under the exemption and a configured control.
Older verifiers require the existing file and loader. Upgrade the verifier
before declaring the exemption.

## Amendment history

Edition 1 proposed December 28, 2026 for issue #32. Awaiting maintainer review.
