---
name: gzl-tier-parity
description: Review parity with GZ Go Lite when planning, changing, or releasing a shared Python-tier command, adoption workflow, managed state, or release contract. Use for an explicit parity review or a change that affects one of those contracts.
---

# Review tier parity

Apply this skill to work on the GZ Lite publisher. For work on an adopting
project, use that project's own workflow.

Identify the affected public behavior and consult the [Go counterpart](https://github.com/tvproductions/gzglite)
and its [parity guide](https://github.com/tvproductions/gzglite/blob/main/docs/feature-parity.md).
The Go tier's initial comparison is GZ Lite v0.14.1. For later work, find the
previously reviewed Go revision and the actual counterpart source or release
relevant to the current change.

Compare inputs, outputs, preserved state, side effects, failure cases, and
completion evidence. Record whether the behavior should match, use a Python-
specific implementation with equivalent behavior, stay language-specific, or be
deferred. Identify reviewed versions or commits and the reason for any
difference. Distinguish a counterpart proposal from verified released behavior.

Record the decision in the owning design, issue, or release record. Link Python-
side improvements that may apply to the Go tier, and consider behaviors originating
in Go. Verify authorized local changes with GZ Lite's own checks. Keep releases,
engineering policy, and decisions with their owners. A parity review gives no
authority to edit the counterpart repository, change component pins, or publish.
