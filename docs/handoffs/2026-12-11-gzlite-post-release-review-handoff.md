# GZ Lite post-release review handoff — December 11, 2026

## Resume here

Reconcile the independent consultation with the published 0.21.0 behavior
before selecting the next change. Start with its reported clean-adopter
`freshen` failure. In a disposable fixture, preview an untouched 0.20.2
adoption using the installed 0.21.0 helper and compare it with an untouched
0.19.0 control. Verify whether the preview treats the original instructions
as locally edited and whether the release-history lookup accounts for the
difference. Use that result to select the scope of a compatible correction.
[Consultation and proposed sequence](../evidence/2026-12-11-gzlite-independent-consultation.md) ·
[Release-history builder](../../tools/build_release_history.py)

The consultation is advisory. The maintainer authorized this handoff and
Git sync for GZ Lite. Confirm which follow-up to implement after reviewing
the evidence. Any proposed change to lite record authority or transaction
ownership requires separate approval of the exact ADR edition under the
[architecture decision policy](../engineering/architectural-decisions.md).
[Current lite records decision](../decisions/ADR-0005-003-own-lite-management-records-in-the-starter.md) ·
[Current continuation decision](../decisions/ADR-0013-002-verify-the-live-lite-continuation.md)

## Save point

At 17:47 CST on December 11, local `main` was at `4b18747`, one commit
ahead of `origin/main` at the published 0.21.0 commit `aff97bc`. The
outgoing scope includes the publisher verification correction, this handoff,
the entry link, and the consultation. Use the commit containing this handoff
to look up its own hosted CI. The [roadmap](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md#selected-0210-scope--dependency-maintenance-and-handoff-routing)
owns release status and links exact release evidence. This is a documentation
save point and 0.21.0 remains the published version.

The follow-up review should separate starter guidance, adopter authority,
agent execution, and host permissions. Check the reported starter-link and
sandbox findings against the pinned versions and current decision boundaries.
The maintainer expressed interest in prioritizing Backplane. The consultation
proposes different readiness criteria, so keep that prioritization open.
Backplane remains disabled. The separate `gz-mcp-lsp` status-consolidation
item is local to that adopter.

Fresh Codex discovery in the publisher found the project-selected
`gzs-session-handoff`, `gzs-git-sync`, and Superpowers verification skill.
The [0.21.0 continuation evidence](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md#selected-0210-addition--verified-lite-continuation)
owns the scoped Codex journal result. The
[December 11 maintenance record](../evidence/2026-12-11-dependency-maintenance.md)
owns dependency freshness evidence. The
[pre-release handoff](2026-12-11-gzlite-0.21.0-continuation-design-handoff.md)
preserves the earlier design checkpoint.
