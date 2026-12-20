# Publisher handoff — settings conformance — December 20, 2026

## Resume here

Use the latest commit that updates this handoff to identify the settings save point.
Check that `main` and `origin/main` are aligned and that the **Check starter**
workflow passed for that exact SHA. The maintainer authorized this handoff and
ordinary Git sync. Release preparation, tagging, and publication require
separate authority. If authorized, use the selected 0.29.0 scope, reconcile the
release mirrors and changelog, and run the release procedure on its candidate.
[Selected scope](../requirements/2026-12-20-mandatory-python-settings.md) ·
[Release procedure](../versioning.md#preparing-and-publishing-a-release)

The first pushed save point, `8c0b6c65a3bab40cf5be6a36c43f19fae0c0061a`,
exposed an offline fixture lock failure on the fresh CI runner. The follow-up
allows registry metadata resolution for the fixture lock and pins its Pydantic
Settings requirement to the publisher's installed locked version.
[Initial CI run](https://github.com/tvproductions/gzlite/actions/runs/50649179047)

The next run cleared the full test step and found the same cache assumption in
wheel installation. The distribution verifier now resolves wheel dependencies
against the exact publisher constraints with registry access on a cold cache.
[Distribution failure](https://github.com/tvproductions/gzlite/actions/runs/50649667637)

## State at capture

At 16:09:35 UTC the checkout was on `main` at
`72fc13b8ac2233e9a4b7c1866e45b2d7f63773f4`, with the outgoing implementation
and evidence in the working tree. The published baseline is **v0.28.2** at
`385ef7895dff4e4aed3325bb5cd8e3bae9f777e4`. The pending **0.29.0 minor** covers
the required settings contract and executable gate, the `gzl` synonym, the
restored adopter startup freshness check, and reviewable release history
through the published tag. The bundle, package, lock and plugin manifests
still mirror 0.28.2 ahead of the authorized release step.
[Published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.28.2) ·
[Startup correction](../evidence/2026-12-20-adopter-startup-freshness.md)

ADR-0020 requires project-owned Pydantic Settings. ADR-0021 requires
`settings.json` and makes the CLI reject invalid or missing files even at
bootstrap. Implemented projects declare a loader and a direct locked
dependency. `gzl verify` and `gzl runtime-settings verify --project .` exercise
the same application loader check. The installed publisher loads its packaged
file and fails on an invalid explicit selection.
[ADR-0020](../decisions/ADR-0020-001-require-typed-python-settings.md) ·
[ADR-0021](../decisions/ADR-0021-001-enforce-python-settings-conformance.md)

The full local suite on managed CPython 3.14.11 and uv 0.13.9 ran 585 tests
with zero failures and two platform skips. The clean wheel and installed
adopter checks passed, as did the workspace, missing-file and model-ownership
controls. Ruff, ty, lock and resource checks passed. The cognitive maximum
was 15 across 1,618 functions. Reuse the matching evidence at its source.
[Verification record](../requirements/2026-12-20-mandatory-python-settings.md#executable-settings-gate)

## Deferred work and local files

The tracked Codex 0.20.0 and Claude Code 0.16.0 catalogs select older
Superpowers and gz-skills than the published bundle. Qualify the newer
binding separately when authorized. Embedded XPPython3 and remaining native
host checks are open. Backplane remains deferred. The two December 16 freshen
preview drafts and the pre-sync policy/roadmap stash are local work.
[Binding handoff](2026-12-20-141648Z-skill-binding-drift-handoff.md)
