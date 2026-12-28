# Adopter documentation and verification for 0.32.0

The maintainer selected the merged documentation requirement and requested
the [issue #32](https://github.com/tvproductions/gzlite/issues/32) exemption
on December 28, 2026. The published [v0.31.1](https://github.com/tvproductions/gzlite/releases/tag/v0.31.1)
tag resolves to `6c3109f1c37d4c7b87ddb792013d8d6f042a122d`. The pending target
is **0.32.0**, a minor under the [0.x policy](../versioning.md#classify-compatibility-within-the-selected-scope).
Both lanes gain a documentation obligation and a new verifier declaration.
The release also includes [publisher maintenance](../evidence/2026-12-28-publisher-maintenance.md)
and the [adopter acceptance case](../engineering/adopter-acceptance-case.md).
The dependency refresh alone established no target.

## Acceptance

- [Issue #33](https://github.com/tvproductions/gzlite/issues/33) requires
  documentation with the change, indexed command manpages, usable help,
  exercised examples, JSON reporting or a documented reason, and a
  project-owned comparison that detects drift in either direction.
  [PR #34](https://github.com/tvproductions/gzlite/pull/34) carries the rule
  in the managed fragment and [adopter guide](../engineering/documentation.md).
  [PR #35](https://github.com/tvproductions/gzlite/pull/35) covers shared
  options, stale links and runnable groups. Exercise the published sample on
  Python 3.14 and 3.12 with a valid control and deliberate omissions and
  leftovers. Verify packaged instructions and adoption. Existing projects
  document touched commands immediately and reconcile their backlog at uptake.
- [Issue #32](https://github.com/tvproductions/gzlite/issues/32) follows
  [ADR-0022 edition 1](../decisions/ADR-0022-001-declare-absence-of-runtime-settings.md).
  Prove both commands honor an explicit project-wide declaration at bootstrap
  and after implementation. Reject malformed and conflicting declarations.
  Exercise a missing file by default, a real loader, and failing and passing
  product tests in a checkout without a file, dependency or loader.
  [Upgrade instructions](../project-configuration.md#projects-without-runtime-settings)
  apply to both lanes.

The publisher's own command reference backlog, a central parser audit for
adopters, changes to the publisher settings model, edits to adopting projects
and companion releases are outside this selection.

## Tier review

Compared Python v0.31.1 and the merged guidance through `a05d7dc` with
[GZ Go Lite's parity guide](https://github.com/tvproductions/gzglite/blob/546979089b40a1452fdd2a54efd396a574793388/docs/feature-parity.md)
and [managed instructions](https://github.com/tvproductions/gzglite/blob/546979089b40a1452fdd2a54efd396a574793388/internal/bundle/payload/managed/AGENTS-gzglite.MD).
Go requires passing project tests after source appears. Preserve that outcome
in Python even when settings are inapplicable. The Python manifest declaration,
uv and Pydantic checks are Python-specific. Propose the same reference coverage
and stale-entry failures to Go through its own command inventory and tests.
Its reviewed instructions lack a manpage rule. Each tier owns its own release.

## Candidate evidence

December 28, Windows, Python 3.14.11 and uv 0.14.0, local development tree
based on `a05d7dc`. A clean copy excluded an existing generated junction in
`dist/adr-qualification` that blocks inventory in the original checkout.

- Ran the guide's comparison on 3.14.11 and 3.12.16 with an invented reporting
  command. The control passed. Removing an option, page, link or example and
  adding a stale page, link or shared option each failed on both interpreters.
  Fresh lite and heavy configurations included the reference, index, comparison
  instructions and settings declaration. The wheel fragment matched its source.
- The [CLI regressions](../../tests/test_verification.py#L171) failed before
  the verifier change. The development CLI reported `settings not applicable`
  through both `gzl verify` and `gzl runtime-settings verify` on the sample.
  Full verification still surfaced the failing product test. A workspace
  fixture passed the standalone settings command and triggered the existing
  single-project restriction in full verification. The affected
  unittest selection ran 71 tests with two platform skips and zero failures. Eleven
  Codex adoption tests passed. The publisher test now supplies a temporary home
  when clearing the environment so its file and override checks run on Windows.
- Bundle validation, resource comparison, wheel and source builds, installed
  distribution checks, affected Ruff checks and format passed. ty passed on
  the affected files and with the Linux target across the project. Native
  Windows ty still reports five POSIX attribute errors in `update_review.py`
  and `update_store.py`, also recorded in PR #34. Embedded XPPython3 execution
  remains unverified. The full release gate awaits the release candidate.

## Release status

Unpublished. Template metadata, both plugin manifests, packaged copies, lock
and runtime stay at 0.31.1 through development. Reconcile the mirrors and dated
changelog in the authorized release commit. Check integration on that candidate,
including installed verification, release integrity and reviewed update from
0.31.1 before publication. Scope selection leaves publishing with the maintainer.
