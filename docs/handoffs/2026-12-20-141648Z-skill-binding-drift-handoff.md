# Publisher handoff — skill binding drift — December 20, 2026

## Resume here

The maintainer requested this handoff and Git sync only. When publisher
binding maintenance is authorized, qualify the published `v0.28.2` catalog for
Codex and Claude Code in disposable checkouts and profiles. Compare the
configured catalog, installed revisions, and sources visible to fresh CLI
sessions at the root, in a nested directory, and outside the checkout. Record
settings preservation and recovery before changing tracked selections.
[Publisher binding procedure](../structure.md#native-development-skills)

Review how startup reports the effective host selection alongside the
project's recorded pins and latest stable upstream releases. Report a mismatch
explicitly before depending on behavior supplied only by the newer skill.
Use the existing freshness and maintenance procedures for adopters. Adopter
bindings have to be checked individually.
[Session-start freshness](../engineering/verification-policy.md#session-start-freshness-is-a-check) ·
[Adopter stack maintenance](../adoption.md#maintaining-the-adopted-stack)

## Observed state

At 14:16:48 UTC, local and remote `main` matched commit
`557d5fb3703a2e7d813579d7a9cbabf09aaf3564`. All three CI jobs passed on that
commit. The published GZ Lite baseline is `v0.28.2` at
`385ef7895dff4e4aed3325bb5cd8e3bae9f777e4`. No successor release version is
selected.
[Exact-commit CI](https://github.com/tvproductions/gzlite/actions/runs/50635488098) ·
[Published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.28.2)

| Selection | gz-skills |
| --- | --- |
| Publisher Codex, catalog `gzlite-0-20-0` | `v0.15.1` |
| Publisher Claude Code, catalog `gzlite-0-16-0` | `v0.15.1` |
| Published GZ Lite bundle and publisher OpenCode pin | `v0.16.3` |

The official latest gz-skills release is `v0.16.3`. The installed Codex
handoff skill matched the pinned `v0.15.1` source byte for byte. The newer
skill explicitly creates a new artifact for a fresh handoff. GZ Lite’s policy
also says “fresh handoff” while defaulting to the existing continuation
record unless a separate checkpoint is requested. The maintainer clarified
that a fresh publisher handoff should be a new file and preserve earlier
handoffs. Review that wording alongside the host bindings.
[Current gz-skills release](https://github.com/tvproductions/gz-skills/releases/tag/v0.16.3) ·
[Handoff policy](../engineering/verification-policy.md#handoff-and-resume)

The earlier handoff records Windows and embedded XPPython3 verification gaps,
Antigravity and Muse evidence, and the recurring Git maintenance race fixed
in the Codex activation fixture. Backplane remains deferred. The two superseded
December 16 preview drafts and the earlier policy and roadmap stash remain
local.
[Previous handoff](2026-12-20-post-0.28.2-publisher-handoff.md)
