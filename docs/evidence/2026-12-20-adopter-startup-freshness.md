# Adopter startup freshness for GZ Lite 0.29.0

The published baseline is `v0.28.2` at
`385ef7895dff4e4aed3325bb5cd8e3bae9f777e4`. The
[selected 0.29.0 minor](../requirements/2026-12-20-mandatory-python-settings.md)
restores the existing [session-start requirement](../engineering/verification-policy.md#session-start-freshness-is-a-check).
The generated fragment buried startup in maintenance prose and left the exact
scope implicit. The project entry point only referred readers to development
stack guidance, and the stack runbook listed other review windows without
naming session start. These are delivery defects in an existing obligation.
[Published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.28.2)

Both lanes must check the project dependency/tool baseline and GZ Lite,
Superpowers, gz-skills, and Backplane independently before carrying out session
work. Use official sources and report drift, stale or unavailable evidence, and
the applicable maintenance action. Startup review is read-only. Existing
adopters receive the fragment through reviewed updates and reconcile the
startup reference in their project-owned instructions. Acceptance requires
the generated instructions for every supported host, equivalent wheel delivery,
and a reviewed update from the published baseline that preserves project rules.

The post-baseline change to isolate a Codex test fixture from Git maintenance is
also a compatible fix. The optional settings recipe and additional harness
qualification records on `main` are preparatory documentation. Host rebinds,
dependency upgrades, platform qualification and Backplane adoption remain
separate work. Run the release gate and reconcile the version mirrors at the
authorized release step.
