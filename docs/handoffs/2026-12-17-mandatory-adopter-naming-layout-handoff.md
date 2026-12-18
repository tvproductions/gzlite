# GZ Lite mandatory adopter naming and layout handoff — December 17, 2026

## Resume here — December 18, 2026

Start with OpenCode skill invocation on this Mac. Repeat the isolated
profile and disposable checkout setup from the discovery receipt. Use
`uv run --locked gzlite run-opencode --project ROOT` to invoke `gzl-update`
for a read-only check against an invented adopter. Capture evidence at the
model request boundary that the selected skill text reached the request.
Run an outside-project control and verify that project and user settings
retain their original bytes. Record the OpenCode version, exact sources
and outcome alongside the discovery evidence. Duplicate handling with an
existing OpenCode user profile remains a separate open check.
[OpenCode discovery receipt](../evidence/2026-12-17-opencode-nested-discovery.md) ·
[Scoped launcher](../adoption.md#opencode)

Windows CLI qualification awaits a Windows host. Verify repository-scoped
skill materialization, discovery and invocation against the selected catalog
when a host is available. Use the v0.4.0 result as a historical control.
[Roadmap](../../ROADMAP.md#close-remaining-nativeplatform-proof-gaps) ·
[Windows control](../evidence/2026-10-18-codex-discovery-verified.md)

GZ Lite 0.27.0 is published at `6d6b8bedf0e09e62d25f59578e495f25b7ba2727`.
The release and roadmap archive are complete. The verified `main` baseline
before this handoff was `e3cabe257013718bacc1ef460090c059056ceded`. No
subsequent release target is selected. Revisit embedded XPPython3 when a
simulator host is available. Backplane remains disabled pending upstream
readiness and explicit adoption. Live catalog activation requires separate
project-scoped authority.
[Release verification](#release-and-checkout) ·
[Prior handoff CI](https://github.com/tvproductions/gzlite/actions/runs/50261511567)

## Published rollout scope

The maintainer selected the completed naming and layout pilot for mandatory
rollout in both Python adopter lanes in **0.27.0**.
The maintainer approved proceeding with the
[rollout design](../superpowers/specs/2026-12-17-mandatory-adopter-naming-layout-design.md)
and its [implementation plan](../superpowers/plans/2026-12-17-mandatory-adopter-naming-layout.md)
in the project conversation. The rollout uses the existing adopter instructions,
Python policy and Astral acceptance guide. A19 records the new verification
obligations for both Python lanes.

The [worked workspace](../../examples/field-workspace/README.md#observed-qualification)
owns the pilot evidence. Publisher-wide lint changes, the broader Ruff and ty
proposal and the rule quota remain deferred.

## Rollout verification

The candidate delivers the mandatory naming, layout and direct runtime
declaration guidance in the generated instructions, with A19 in the Astral
acceptance matrix. The publisher's four hooks, bundle and both native catalog
checks, packaged-resource parity, source-independent build and isolated
distribution verifier passed. The prior publisher test run reported 556 tests
with two skips. The final four-hook run passed after the reviewed files settled.
A clean installed CLI wrote the revised guidance using an invented release
fixture. The published 0.26.0 fragment failed the new-content control.

The managed Python 3.14.11 worked workspace passed its four hooks and effective
Ruff and ty checks at the root and in both member roles. Deliberate controls
rejected invalid names and types, invalid member paths, normalized distribution
collisions, missing runtime declarations for root and member imports,
optional/dev-only and `TYPE_CHECKING` dependency omissions, ambiguous and
missing ownership, malformed source and missing configured members. After
restoration the suite passed. Independent and combined clean wheel installs
verified public behavior and declared requirements.

At the rollout checkpoint, the standalone X-Plane baseline and declaration
check API probe passed on managed Python 3.12.16. The cognitive measurement
then reported 60 functions above 15. The rollout changed no Python in that
measured scope.
[Implementation plan](../superpowers/plans/2026-12-17-mandatory-adopter-naming-layout.md) ·
[Acceptance matrix](../engineering/astral-acceptance.md#requirement-and-evidence-matrix) ·
[Worked controls](../../examples/field-workspace/README.md#exercise-the-enforcement) ·
[Publisher preflight](../evidence/2026-12-16-0.26.0-release.md#december-17-release-analysis)

## 0.27.0 acceptance follow-up

The follow-up refactors internal checks, transaction phases, trace analysis
and test fixtures. It addresses the publisher's complexity backlog without
changing the pending minor scope or the version mirrors. Against the 60
violations at `09d9b98bc11847ad709739e3d749fed09a411828`, locked
`gz-mindload` 0.1.1 qualified all 42 controls on managed Python 3.14.11.
Across `src`, `tests` and `tools`, it measured 1,549 functions, maximum 15,
zero above 15 and zero errors. Lizard measured 1,633 functions, maximum 20
and zero violations. Ruff C901 passed. Reproduce with the
[cognitive commands](../engineering/cognitive-integration.md#run-the-publishers-on-demand-checks)
and the [C/C/C contract](../engineering/ccc-contract.md).

December 18 preflight at `a1c6a923cf638c610fff33b7d290dc127f4268f9`
reproduced the 60 violations on the prior commit and zero on `main`, with
the same scorer, runtime family and source scope. The local checkout gate
passed all four hooks, bundle validation, the source-independent build and
the isolated distribution verifier. The exact-commit workflow passed the
publisher gate, release integrity and standalone X-Plane jobs.
[Check starter](https://github.com/tvproductions/gzlite/actions/runs/50240870621)

All 43 checker tests passed again at preflight. The remediation also verified
packaged-resource parity, release-history byte parity, deptry and the import
boundary. Independent review found a reduction in supported
inventory traversal depth. A regression test reproduced it, then passed
after restoring one traversal frame per directory. The publisher gate and
installed artifact checks passed after that fix.

The standalone X-Plane baseline passed at preflight on managed Python 3.12.16.
The embedded runtime and behavior remain unverified. The maintainer will
revisit embedded qualification after 0.27.0 when a working X-Plane/XPPython3
host is available. The standalone baseline remains in the 0.27.0 gate.

The maintainer kept Backplane deferred. The pinned v0.4.0 revision,
`0963ecd460cce3219bbb7100bab9c068025871b6`, passed its upstream Windows, macOS
and Ubuntu CI and checks of both skill structures and their linked files.
All nine OpenCode adapter tests passed again at preflight from a detached
checkout of the pin. GitHub CLI 2.108.0 returned all 15 required
fields for a read-only issue intake and exposed the required label and
closure-reason flags. Combined-stack discovery and behavioral conformance
remain unverified. The pinned plugin stays disabled in 0.27.0. Revisit
conformance at an explicitly authorized adoption after upstream readiness
review.
[Pinned Backplane release](https://github.com/tvproductions/superpowers-backplane/releases/tag/v0.4.0) ·
[Exact-revision CI](https://github.com/tvproductions/superpowers-backplane/actions/runs/46256856055) ·
[Conformance contract](../adoption.md#repository-owned-installation-and-brownfield-repair)

### 0.27.0 release rehearsal

The published baseline is v0.26.0 at `e262de8495a8c1e75c03095137ad286bb2988f84`.
The A19 naming, layout and direct-declaration rollout governs the 0.27.0
minor. Preflight found that reviewed updates from v0.26.0 required a
snapshot beyond the embedded history's v0.25.0 boundary. The history test
reproduced the missing revision. The rebuilt history includes the exact
v0.26.0 snapshot and passed all 26 history tests. The installed CLI verifier
uses that snapshot to exercise export, conflict resolution, apply and undo.

Disposable commit `28bded23179470c2bc08a8d1aef8655328377627` used uv 0.14.0
and managed CPython 3.14.11. It passed the annotated-tag release guard, the
version and resource mirror checks, all four publisher hooks, both catalog
checks, the source-independent build and the installed CLI gate. The
standalone X-Plane gate passed on managed CPython 3.12.16. The worked
workspace passed its four hooks and CLI smoke test. Its deliberate invalid
names, bad return type and missing direct declaration failed as expected.

The 43 analyzer tests, Ruff C901, Lizard C/C/C, cognitive check, deptry and
the import contract passed. Cognitive and Lizard reported zero violations
at maxima 15 and 20. Focused branch coverage of history and update modules
was 86%. Interrogate reported 59.9% publisher source docstring coverage.
Vulture flagged two unused context-manager protocol arguments in a test
fixture. Bandit reported no high-severity findings. Its one medium finding
flagged a YAML load that uses a `SafeLoader` subclass and rejects explicit
tags. The low findings cover expected subprocess dispatch, assertions and a
boolean hook setting. The synthetic Cosmic Ray qualification passed with two
killed and two surviving mutants and the expected baseline error controls.

The three locked inventories reported no newer registry versions. Official
sources confirmed the pinned CI tools, managed CPython patches and exact
component release revisions. OSV returned zero advisories for 81 unique
registry-backed pins. The rehearsal used a fixture tag in the disposable
clone. Canonical version mirrors remain at 0.26.0. Exact-commit hosted CI
and the published release guard still belong to the canonical release.

## Dependency maintenance

Completed the December 17 update of the standard, standalone X-Plane and
worked workspace locks. The maintenance uses the existing latest-stable
commitment and fits the selected 0.27.0 minor. The published baseline and
package version mirrors remain 0.26.0.

| Selection | Before | Candidate |
| --- | --- | --- |
| uv and uv_build | 0.13.17 | 0.14.0 |
| Ruff | 0.17.7 | 0.17.8 |
| ty | 1.4.0 | 1.5.0 |
| Import Linter | 2.17 | 2.18 |
| Lizard | 1.26.1 | 1.26.2 |
| Codex CLI qualification | 0.178.0 | 0.179.0 |
| Lock transitives | filelock 4.6.1, platformdirs 4.15.1, virtualenv 21.18.1 | filelock 4.6.2, platformdirs 4.16.0, virtualenv 21.19.0 |

The CI uv pin, shipped adopter recipe digests and four fixture build-backend
pins reflect the migration. The executable minimum remains uv 0.13.5. The
prior supported uv 0.13.17 read all three new locks. A checksum-verified
uv 0.14.0 provisioned both approved CPython patches, 3.14.11 and 3.12.16,
from an empty temporary interpreter directory using Astral build 20261215.
CPython 3.15.3 is the newest stable family and the standard baseline retains
Python 3.14 under N-1. The shipped runtime code has no new Python family
requirement. The separate embedded XPPython3 host remains unverified.
[uv release](https://github.com/astral-sh/uv/releases/tag/0.14.0) ·
[Astral managed build](https://github.com/astral-sh/python-build-standalone/releases/tag/20261215) ·
[Ruff release](https://github.com/astral-sh/ruff/releases/tag/0.17.8) ·
[ty release](https://github.com/astral-sh/ty/releases/tag/1.5.0) ·
[Lizard release](https://pypi.org/project/lizard/1.26.2/) ·
[Import Linter release](https://pypi.org/project/import-linter/2.18/)

Official GitHub and registry checks confirmed the unchanged project selections
for the other direct packages, actions/checkout 7.0.1, setup-uv 10.4.2,
Superpowers 7.1.0, gz-skills 0.16.3 and deferred Backplane 0.4.0. Three
universal outdated checks reported no outstanding registry versions.
OSV returned no known advisories for 81 unique exact versions across the
registry-backed lock entries and build backend, with no missing responses.
[Standard lock](../../uv.lock) · [Standalone lock](../../baselines/xplane/uv.lock) ·
[Worked workspace lock](../../examples/field-workspace/uv.lock) ·
[Published component pins](../../bundle.json)

The standard publisher hooks, source-independent build and installed
distribution checks passed, along with the standalone X-Plane check and all
four worked workspace hooks. The worked packages built and passed a clean
runtime-only install. Lizard preserved the prior corpus's locations and scores
before the qualification fixture changed. One qualified test function name
lost a duplicated parent prefix. The new fixture counted a Unicode inline
function and matched equivalent inline and multiline conditional scores.
The analyzer suite, C/C/C at 20, Ruff C901, cognitive ceiling 15, deptry and
the import contract passed. uv 0.14's cache and certificate defaults worked
for the tested macOS artifacts. Hosted platform jobs still need the exact
pushed SHA.

Codex CLI 0.179.0 passed both checkout-local activation replays and verified
37 skills from the exact 0.26.0 catalog at the root and under `src/` in a
disposable publisher checkout. The outside control and profile configuration
checks passed. The live Codex and Claude development bindings still select
their previously qualified 0.20.0 and 0.16.0 catalogs. Moving them to a new
active catalog requires separate project-scoped preparation and activation
authority. Backplane stays deferred.
[Codex release](https://github.com/openai/codex/releases/tag/rust-v0.179.0) ·
[Native binding procedure](../structure.md#native-development-skills)

## CLI qualification

The maintainer set native qualification scope to CLI harnesses and tools.
The roadmap and native guidance carry that decision. The attached
qualification records cover Claude Code project-scoped discovery, its
explicit nested-directory control, and OpenCode nested-server discovery.
Codex CLI discovery and invocation evidence is in the earlier macOS receipt.
Windows CLI, embedded XPPython3 and Backplane evidence remain open.
[Roadmap](../../ROADMAP.md#close-remaining-nativeplatform-proof-gaps) ·
[Claude Code](../evidence/2026-12-17-claude-code-project-discovery.md) ·
[OpenCode](../evidence/2026-12-17-opencode-nested-discovery.md) ·
[Codex CLI](../evidence/2026-12-17-native-platform-discovery.md#codex-cli-01780-passed)

## Release and checkout

The previous published baseline was `v0.26.0` at
`e262de8495a8c1e75c03095137ad286bb2988f84`. The rollout work started from synchronized
`main` at `2678dd39e8c85b76cbf5d16a2cc1c58c646b938e`. An isolated Codex CLI
0.178.0 profile verified the exact tracked catalog after that fast-forward. It found
all four required sync and development skill identities and 37 selected
skills at the root and in `src/`, with zero from the catalog outside.

The annotated `v0.27.0` tag and GitHub release identify
`6d6b8bedf0e09e62d25f59578e495f25b7ba2727`. The version mirrors and installed
CLI report 0.27.0. The local release gate passed with uv 0.14.0 and managed
CPython 3.14.11. The publisher gate, release integrity and standalone X-Plane
jobs passed on the exact tagged commit. The published release guard returned
no findings. A separate read-only probe on Codex
CLI 0.178.0 verified the publisher's tracked v0.20.0 binding in a disposable
profile. Root and nested discovery found all 37 selected skills, the outside
control stayed the same, and the profile and project settings matched their
original checksums.
[GitHub release](https://github.com/tvproductions/gzlite/releases/tag/v0.27.0) ·
[Exact-commit CI](https://github.com/tvproductions/gzlite/actions/runs/50258792200)

The earlier overlapping roadmap review is preserved in a local stash, and
the superseded December 16 preview drafts remain local.
[Published release evidence](../evidence/2026-12-16-0.26.0-release.md) ·
[Version procedure](../versioning.md#required-version-decision-procedure)
