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

## Implementation preflight

[Commit 4d65f94](https://github.com/tvproductions/gzlite/commit/4d65f94e1754555609ea4cb4e44282e8bf7bf4b0)
passed [gate, release integrity and the standalone X-Plane baseline](https://github.com/tvproductions/gzlite/actions/runs/52413271831).
The gate included full hooks, catalog validation, a source build and isolated
distribution checks. Ubuntu 26.04 under WSL used managed Python 3.14.11 and
uv 0.14.0. The history check through v0.31.1 matched 49 releases. The release
guard returned no findings against the published baseline.

The installed development wheel also exercised the reviewed update with the
distribution fixture's source changed from v0.26.0 to the actual v0.31.1
snapshot. Two exports agreed. Unresolved conflicts blocked apply. The
reviewed merge kept local guidance and the adopter's roadmap and changelog.
Rollback restored the original tree and a second preview left it intact.
This used a disposable local target. Repeat with the versioned 0.32.0 candidate.

The locked hygiene group measured `src tests tools` unless stated otherwise.
The [previous qualification failure](../evidence/2026-12-14-gz-mindload-qualification.md)
remains historical evidence. The current checks extend the
[December 28 baseline](../evidence/2026-12-28-publisher-maintenance.md#december-28-companion-update).

- Ruff 0.17.8 C901 passed on `src tests tools/engineering`. Lizard 1.26.2
  measured 1,708 functions with maximum 20. Qualified gz-mindload 0.1.1
  measured 1,624 functions with maximum 15. All 43 analyzer tests passed.
- deptry 0.25.1 and Import Linter 2.18 passed. Locked uv audit and pip-audit
  2.10.1 on hashed registry pins found no known vulnerabilities across the
  publisher, X-Plane and workspace locks (83, 76 and 20 registry entries,
  respectively, excluding local packages).
- Coverage 7.18.1 measured 77% combined statement and branch coverage across
  the two verifier modules for eight focused tests. The Cosmic Ray 8.10.0
  compatibility fixture killed two mutants and left two alive. This measures
  the test tool's behavior on invented code.
- Bandit 1.9.4 matched the parent by file, rule, severity, confidence and
  message. There were 246 low findings. The single medium finding, B506,
  flags the [workflow parser](../../src/gzlite/verification_yaml.py#L73).
  Its loader derives from `yaml.SafeLoader` and rejects explicit tags and
  anchors before loading. Vulture 2.16 at 80% confidence flagged interface
  parameters in the settings source callback and ADR test context manager.
  Interrogate 1.7.0 measured 59.4% in `src` and 34.1% overall against 80%.
  The documentation backlog and platform gaps remain with the maintainer at
  release review. Acceptance remains conditional.

## Host evidence and limits

On December 28, 2026 the maintainer's Windows log recorded X-Plane
12.4.4-r2 (build 124419) loading XPPython3 4.8.0 and initializing embedded
CPython 3.12.2. The XPPython3 log also recorded the updater running under
3.12.2. This qualifies the observed startup and interpreter identity only.
A callback reported a replaced airspeed dataref. The log did not identify
its caller. Deployment still needs the consuming plugin's actual entry point,
dependencies, settings behavior and host tests. GZ Lite ships standalone
[development tools](../../baselines/xplane/README.md) pinned to Python 3.12.16.
The simulator owns its embedded interpreter.

The [development binding](../structure.md#native-development-skills) selects
the released 0.31.1 catalog. Its Windows Codex discovery covered the repository
root and a nested path with an outside control. The selected 0.32.0 bundle
retains Superpowers 7.1.0 and inactive Backplane 0.4.0. The
[December 28 combination review](../evidence/2026-12-28-publisher-maintenance.md#december-28-companion-update)
covers the exact gz-skills 0.17.1 source and its two release procedure changes.
The update leaves ownership, skill routing and the ADR template intact. Existing
publisher use of 0.17.0 and isolated qualification of 0.17.1 have separate
scope. New native activation, combined Backplane readiness and project-local
Claude discovery remain unverified.

## Release decision

The maintainer explicitly authorized pushing and publishing 0.32.0 with the
documented limits. This minor reconciles the release metadata, catalogs, lock
and packaged resources in a single commit. The [changelog](../../CHANGELOG.md#0320--december-28-2026)
owns the final notes. The annotated tag and the GitHub release identify the
shipped revision. Require the exact commit's hosted gate and release integrity
checks before publishing and verify the published record afterward.

The December 28 preflight used the [locked stack](../../bundle.json) and the
[85-name inventory](../evidence/2026-12-28-publisher-maintenance.md#december-28-companion-update).
The [0.2.0 analyzer release](https://github.com/tvproductions/gz-mindload/releases/tag/v0.2.0)
postdates the maintenance review. The maintainer owns requalification at the
next authorized maintenance. The 0.1.1 results above apply to this lock.
