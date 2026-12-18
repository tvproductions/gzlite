# GZ Lite mandatory adopter naming and layout handoff — December 17, 2026

## Resume here

At the December 18 continuation checkpoint, the naming and layout rollout,
publisher cognitive remediation, and dependency refresh are ready to carry
forward into 0.27.0 release preparation. Start with the live `origin/main`
tip and its exact `Check starter` run. Then reconcile the
[release acceptance gates](../versioning.md#preparing-and-publishing-a-release)
against the candidate. The maintainer confirmed embedded XPPython3 cannot be
tested on this machine and directed that Backplane remain deferred. Live
Codex and Claude catalog activation requires separate project-scoped authority.

The maintainer selected mandatory rollout of the completed naming and layout
pilot for both Python adopter lanes. The selected minor target is **0.27.0**.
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

All four publisher hooks and all 43 checker tests passed. Catalog validation,
packaged-resource parity, the source-independent build, isolated installed
distribution checks, release-history byte parity, deptry and the import
boundary check passed. Independent review found a reduction in supported
inventory traversal depth. A regression test reproduced it, then passed
after restoring one traversal frame per directory. The publisher gate and
installed artifact checks passed after that fix.

The standalone X-Plane baseline passed again on managed Python 3.12.16.
The maintainer confirmed this machine has no X-Plane/XPPython3 host. The
embedded runtime and behavior remain unverified and require a working host.

The maintainer kept Backplane deferred. The pinned v0.4.0 revision,
`0963ecd460cce3219bbb7100bab9c068025871b6`, passed its upstream Windows, macOS
and Ubuntu CI, nine local OpenCode adapter tests and checks of both skill
structures and their linked files. GitHub CLI 2.108.0 returned all 15 required
fields for a read-only issue intake and exposed the required label and
closure-reason flags. Combined-stack discovery and behavioral
conformance remain unverified. Release acceptance remains conditional on the
open host and Backplane evidence.
[Pinned Backplane release](https://github.com/tvproductions/superpowers-backplane/releases/tag/v0.4.0) ·
[Exact-revision CI](https://github.com/tvproductions/superpowers-backplane/actions/runs/46256856055) ·
[Conformance contract](../adoption.md#repository-owned-installation-and-brownfield-repair)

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

The published baseline is `v0.26.0` at
`e262de8495a8c1e75c03095137ad286bb2988f84`. Version mirrors remain at 0.26.0
until an authorized release commit. The rollout work is based on synchronized
`main` at `2678dd39e8c85b76cbf5d16a2cc1c58c646b938e`. An isolated Codex CLI
0.178.0 profile verified the exact tracked catalog after that fast-forward. It found
all four required sync and development skill identities and 37 selected
skills at the root and in `src/`, with zero from the catalog outside.

On resume, fetch `origin/main`, verify the published tag, and check `Check
starter` for the exact tip. Known publisher cognitive findings are retained
in the release acceptance record. The earlier overlapping roadmap review is
preserved in a local stash, and the superseded December 16 preview drafts
remain local.
[Published release evidence](../evidence/2026-12-16-0.26.0-release.md) ·
[Version procedure](../versioning.md#required-version-decision-procedure)
