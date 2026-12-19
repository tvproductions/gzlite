# Handoff and resume routing for GZ Lite 0.28.2

Published baseline **v0.28.1** at `6b7e8b3532b1bf1a282a77cb2e0c748bf6d1d4c5`.
The pending **0.28.2 patch** clarifies the existing prompt contract for the
publisher and every adopter. GZ Lite 0.22.0 established a fresh save and Git
sync for bare `handoff`. The published continuation workflow already assigns
record selection and readback to the existing owner. The instructions now
name the selected skills and require the next authorized action on `resume`.
Existing adopters receive the correction through their reviewed starter
update. Record layout, Git and release authority, and the component pins stay
with their existing owners.
[Published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.28.1) ·
[0.22.0 governing scope and native checks](https://github.com/tvproductions/gzlite/blob/v0.22.0/ROADMAP.md#selected-0220-scope--synchronize-handoffs-by-default) ·
[Continuation decision](../decisions/ADR-0013-002-verify-the-live-lite-continuation.md)

## Included scope and release checks

The publisher instructions and the managed adopter fragment bind both prompts.
The existing lite selector and revision checks still govern a live lite
continuation. In either lane, preserve the project's own record and sync
procedures. Accept the correction when the generated and packaged fragment
carry the bindings, continuation checks pass, and the applicable release gate
verifies the exact candidate. Check the bare prompts in fresh host sessions
using disposable repositories and a local remote. A successful `handoff`
must leave a verified fresh handoff in the remote tip. The `handoff only`
control must leave both tips at their starting revisions. A fresh `resume`
must perform the handoff's authorized next action. A blocked sync must retain
the saved handoff. Reuse prior verification where inputs and scope match.
Version mirrors and publication are pending the authorized release step.
Native rebinds, platform qualification and Backplane adoption are outside
this patch.
[Prompt policy](../engineering/verification-policy.md#handoff-and-resume) ·
[Adopter update procedure](../updating.md#canonical-sequence)

## Local verification

The delivery regression reproduced the missing routing section in the
generated fragment and passed with the correction. The focused fragment and
resource checks and all nine records continuation tests passed. A
source-independent wheel installed in a clean environment and generated the
exact routing section through the Codex, Claude and OpenCode configuration
paths. Fresh Codex CLI 0.179.0 inventories found the router, handoff and Git
sync skills at the root and in `src/` from the tracked catalog. The outside
control found none from that catalog and user settings matched their original
bytes. Fresh prompt-level trials on the exact candidate remain pending.

## Companion consistency

The published gz-skills v0.16.3 router at
`d61f9805e63b261508f5507802e07bb3b18d658b` already names both prompts and
defers record selection and Git sync to the project. The portable handoff
skill continues authorized work on resume. Its Codex picker metadata and
the Git sync skill's metadata require explicit invocation. The publisher's
tracked v0.20.0 catalog still selects gz-skills v0.15.1, whose router lacks the
bare-prompt binding. Direct project routing and the documented fallback
cover that selected revision without changing the native binding. Backplane
retains its own handoff authority when explicitly adopted. Its published
v0.4.0 remains deferred in the bundle.
[Published router](https://github.com/tvproductions/gz-skills/blob/d61f9805e63b261508f5507802e07bb3b18d658b/skills/gzs-router/SKILL.md#handoff-and-resume) ·
[Portable handoff procedure](https://github.com/tvproductions/gz-skills/blob/d61f9805e63b261508f5507802e07bb3b18d658b/skills/gzs-session-handoff/SKILL.md) ·
[Backplane handoff](https://github.com/tvproductions/superpowers-backplane/blob/0963ecd460cce3219bbb7100bab9c068025871b6/HANDOFF.md) ·
[Publisher binding](../structure.md#native-development-skills)
