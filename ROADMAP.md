# Roadmap

## Selected 0.24.0 scope — verify established adopters with independent unittest suites

Published baseline **0.23.0** at `30427c5581e51d98cb6811907b911dd8a189d034`.
Target **0.24.0 / minor** lets standalone verification accept an established
adopter's standard direct unittest hook and run explicitly declared independent
suites. `gz-mcp-lsp` supplies the observed case. Its routine hook runs `tests/`,
and its separately owned engineering tests use the `hygiene` dependency group.
Require the verifier to execute and account for both suites without changing the
adopter's hook, hosted CI, or test selection. Keep bootstrap and the canonical CI
recipe on the existing verifier hook. Verify both supported hook paths, exact
ownership and failure propagation through the installed CLI and replay the adopter
in a disposable checkout.

This release also carries the publisher documentation repair. Restore current
template update instructions, fix broken local links, and use historical sources
for references to retired files or superseded text. Clarify when to use the
existing ADR policy and bring verification cost into commit planning in the
publisher and adopter instructions. Verify links, version mirrors and packaged
catalogs. The release commit sets the bundle, package, lock, plugin manifests,
and catalogs to 0.24.0.
[Published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.23.0) ·
[Changes](CHANGELOG.md#0240--december-14-2026)

### 0.24.0 candidate evidence

The Windows verifier suite ran 46 tests with two platform skips. The full
publisher hooks and isolated distribution checks passed on managed CPython
3.14.11 and uv 0.13.15. The subsequent planning guidance was checked through
its links, resource mirror, and rendered instructions from the rebuilt wheel.

The installed local 0.24.0 preview replayed `gz-mcp-lsp` at
`90a643413867bdae4faa5f6e0827b76f12ddc012` with its direct hook. It ran 202
product tests with 31 skips and passed 29 engineering tests. The disposable
adopter patch declares the nine affected Markdown archives and the engineering
suite. The archive index points to ten original sources matched by Git blob.
The adopter's GitHub branch still carries its own gate and release scope.
[Adopter revision](https://github.com/tvproductions/gz-mcp-lsp/tree/90a643413867bdae4faa5f6e0827b76f12ddc012)

### December 14 release preparation

The local 0.24.0 rehearsal started from `190151f69e502a1010f551ecc797b020c1af1c4f`
and included the verifier's document-validation extraction. The extraction
reduced `verify_project` from complexity 22 to within the ceiling of 20.
On macOS ARM64 with Astral-managed CPython 3.14.11 and uv 0.13.15, Ruff check,
Ruff format, ty and unittest passed. The runtime, package and lock, both
starter plugin manifests, both marketplace names, and wheel resources agreed
on 0.24.0. `gzlite validate`, the source and wheel build, and isolated
distribution checks passed. Local links passed across 221 tracked Markdown
files, with the two unrendered instructions templates checked through the
installed distribution. The publisher release guard passed against the
existing version tags. The publisher kept its 0.23.0 mirrors during
preparation. [Release procedure](docs/versioning.md#preparing-and-publishing-a-release)

The installed 0.24.0 wheel ran both suites in a disposable adopter with a
direct unittest hook. It surfaced an independent suite assertion failure and
an unowned test file, and preserved the hook bytes. The distribution check
also exercised the canonical verifier hook. The focused verifier suite ran
32 tests with one platform skip and measured 64% combined statement and
branch coverage across the three verifier modules. Coverage was lowest in
`verification_unittest.py` at 38%. Ruff C901,
Lizard C/C/C (1,373 functions, maximum 20), all 43 checker tests, deptry, and
Import Linter passed. The Cosmic Ray fixture recorded two kills and two
survivors with the expected worker outcomes.

The [standard](uv.lock) and [standalone](baselines/xplane/uv.lock) inventories
each matched the latest stable PyPI releases for 75 registry packages.
OSV reported zero advisories and zero skips in each hashed export. The
standalone checks passed on managed CPython 3.12.16. Official releases
confirmed CPython 3.14.11 and 3.12.16, Astral build 20261211, uv and uv_build
0.13.15, Superpowers 7.1.0, Backplane 0.4.0, checkout 7.0.1, and setup-uv
10.4.2. The component and Action pins matched their tag commits.
[CPython](https://www.python.org/ftp/python/) ·
[Astral build](https://github.com/astral-sh/python-build-standalone/releases/tag/20261211) ·
[uv](https://github.com/astral-sh/uv/releases/tag/0.13.15) ·
[uv_build](https://pypi.org/project/uv-build/0.13.15/)

The rehearsed bundle selected gz-skills 0.16.2. The verified 0.16.3 tag peels to
`d61f9805e63b261508f5507802e07bb3b18d658b`, and its catalog check returned
zero findings. The [subsequent maintenance](#december-14-dependency-maintenance)
closed that freshness finding.
Interrogate remains below the 80% threshold at 68.9%. Vulture retained 11
candidates. Bandit reported 59 low findings and the previously reviewed B506
finding at the SafeLoader-derived YAML parser. Complexipy results remain
diagnostic. Cognitive scoring is **DEFERRED / measurement UNKNOWN** at
ceiling 15. Candidate native discovery and embedded XPPython3 remain
unverified at preflight. Backplane remains disabled. Strict acceptance
remains open. [gz-skills 0.16.3](https://github.com/tvproductions/gz-skills/releases/tag/v0.16.3) ·
[Cognitive deferral](docs/engineering/cognitive-integration.md#starter-wide-qualification-deferral)

### Maintainer acceptance

On December 14, 2026, the maintainer accepted the verified 0.24.0 candidate
with the preflight findings above in view (`accept release`). Acceptance is
conditional and covers the verifier and documentation scope. The gz-skills
freshness finding was open at acceptance. The subsequent maintenance records
the affected gates. Carry the documented analysis and native limits into
publication review. On December 14 the maintainer separately authorized
publication (`publish 0.24.0`). The GitHub release record and its annotated tag
identify the published commit.
[Release record](https://github.com/tvproductions/gzlite/releases/tag/v0.24.0)

### December 14 dependency maintenance

The maintainer invoked `gzs-update-dependencies` for the publisher. The bundle,
both marketplace catalogs, OpenCode source pin, and packaged copies now select
gz-skills 0.16.3 at `d61f9805e63b261508f5507802e07bb3b18d658b`. The tagged
package passed the catalog check and both OpenCode adapter tests. Its OpenCode
installation guide still lists 0.16.2. The publisher config selects the exact
0.16.3 source SHA. [gz-skills release](https://github.com/tvproductions/gz-skills/releases/tag/v0.16.3)

In a disposable OpenCode 2.5.1 profile, the scoped launcher reported the
exact Superpowers and gz-skills source SHAs as active. Native discovery
resolved `using-superpowers`, `gzs-update-dependencies`, and `gzl-update`
from their selected sources. The outside project discovered none of those
three skills. Backplane was absent from the project's active plugin inventory.

The checkout-local activation qualification now provisions Codex CLI 0.177.4
from npm, up from 0.177.3. The local macOS replay verified both conversion and
recovery paths, the selected 0.18.2 and 0.20.0 skill sources at root and nested
paths, and the outside discovery and profile controls. npm audit returned zero
advisories. This replay qualifies the workflow's CLI patch with the published
fixture catalogs. Hosted qualification of the new workflow pin and Codex and
Claude discovery of the 0.24.0 catalog remain pending.
[Codex CLI release](https://github.com/openai/codex/releases/tag/rust-v0.177.4)

Both [standard](uv.lock) and [standalone](baselines/xplane/uv.lock) locks passed
`uv lock --check`. A renewed PyPI comparison found all 75 registry packages per
lock and uv_build 0.13.15 current, so both locks retain their existing versions.
The earlier OSV result applies to those exact lock inventories. The managed
Python, uv, GitHub Actions, Superpowers, and disabled Backplane selections
continue to match their official stable releases. Retain the existing Python
file APIs. A future `Path.copy()` migration would need evidence for symlink,
metadata, and recovery behavior, and the XPPython3 baseline must use its
separate 3.12 family. [Python 3.14 opportunities](docs/engineering/python314-opportunities.md)

The updated disposable 0.24.0 candidate passed all four hooks, bundle and
marketplace validation, resource parity, the source and wheel builds, and
isolated distribution verification on managed CPython 3.14.11 and uv 0.13.15.
The standalone X-Plane checks passed on managed CPython 3.12.16. The publisher
release guard passed against the existing tags. Preflight analysis findings,
embedded XPPython3 evidence, and the Backplane deferral retain their recorded
status.

## Selected 0.23.0 scope — verify adopters with fixtures and archived docs

Published baseline **0.22.0** at `8a7790edbf4817882c60cf27e09591d3f33e50b5`.
Target **0.23.0 / minor** adds opt-in declarations for the two files reported
in [issue #30](https://github.com/tvproductions/gzlite/issues/30). The maintainer
selected executable support on December 13, 2026. Qualify standalone and uv
workspace fixtures, active and archived links, invalid declarations, continued
unittest accounting, and the installed CLI. Existing verification settings
remain valid. Publication and adopter migration have separate scope. See the
[design](docs/superpowers/specs/2026-12-13-verifier-fixtures-and-archives-design.md)
and [published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.22.0).

On Windows with CPython 3.14.11, 40 verifier tests passed and two were skipped
for platform applicability. The source build and isolated wheel checks passed.
A disposable replay at the reported adopter SHA
cleared both #30 diagnostics with only the new declarations in its root
settings. The verifier next reported a broken link in
`docs/engineering/astral-guidance-evaluation.md`. The adopter's full verifier
pass remains open. [Adopter revision](https://github.com/tvproductions/gz-mcp-lsp/tree/30d5fef195e7ec8226519005d75aeabeafd01d8d)

### 0.23.0 release preflight

The maintainer authorized publication and release-scope maintenance on
December 13, 2026. The bundle, both catalogs, and the OpenCode source pin now
select gz-skills 0.16.2 at `a16178af1646932bb39c8960226807a2c40c136d`.
The 0.16.1 and 0.16.2 changes affect repository hygiene and agent context
measurement. Upstream verified both skills in Codex, Claude Code, and OpenCode.
The existing publisher bindings have their own native evidence. Discovery of
the new bundle in GZ Lite and embedded XPPython3 remain unverified. Backplane
remains disabled and deferred.
[gz-skills 0.16.1](https://github.com/tvproductions/gz-skills/releases/tag/v0.16.1) ·
[gz-skills 0.16.2](https://github.com/tvproductions/gz-skills/releases/tag/v0.16.2)

The first release hook run found a fixed gz-skills version assertion. The test
now checks that the bundle, validator output, and OpenCode selection agree. The
source archive includes the OpenCode config used by that test.

The registry comparisons found no newer stable packages in either lock. OSV
reported no known advisories and zero skips across 75 hashed requirements per
baseline. The standard runtime was managed CPython 3.14.11. The standalone
X-Plane gate passed on managed 3.12.16. The approved Python patches, managed
build, uv and uv_build 0.13.15, and the two Actions pins matched official
releases. Superpowers 7.1.0 and Backplane 0.4.0 matched their exact tag revisions.
The root lock changes only the publisher version. The X-Plane lock is unchanged.
[Python releases](https://www.python.org/ftp/python/) ·
[Managed build](https://github.com/astral-sh/python-build-standalone/releases/tag/20261211) ·
[uv](https://github.com/astral-sh/uv/releases/tag/0.13.15) ·
[Checkout](https://github.com/actions/checkout/releases/tag/v7.0.1) ·
[setup-uv](https://github.com/astral-sh/setup-uv/releases/tag/v10.4.2)

Ruff C901, Lizard C/C/C (1,366 functions, maximum 20), all 43 checker tests,
deptry and Import Linter passed. The Cosmic Ray fixture recorded two kills and
two survivors with normal workers and distinguished the timeout and launch
failure controls. The four #30 tests saved traces for all 17 CLI calls and
recorded 75% combined statement and branch coverage of the two verifier
modules. Interrogate reported 68.8% against 80%. Vulture retained 11
candidates. Bandit retained 59 low findings and the reviewed B506 finding at
the SafeLoader-derived YAML parser. Complexipy reported diagnostic findings.
Cognitive qualification remains **DEFERRED / measurement UNKNOWN** at ceiling
15. Acceptance is conditional.
[Starter gates](docs/engineering/verification-policy.md#starter-checkout-gates) ·
[Cognitive deferral](docs/engineering/cognitive-integration.md#starter-wide-qualification-deferral)

## Selected 0.22.0 scope — synchronize handoffs by default

The minor also covers opt-in [checkout-local Codex activation tooling](docs/superpowers/plans/2026-12-13-codex-local-activation.md).
The [approved design](docs/superpowers/specs/2026-12-13-codex-local-activation-design.md)
preserves existing interfaces. [Two-machine CLI qualification](docs/evidence/2026-12-13-codex-sync-replay.md#two-machine-cli-qualification) passed.
Publisher conversion awaits a separately approved, coordinated first pull.
The handoff requirement below remains independent.
The minor also narrows [routine publisher checks](docs/engineering/verification-policy.md#select-scope-not-ceremony)
while retaining full integration CI and release checks.

Published baseline **0.21.2** at `09f211ca16354ea1c6b74d6b650c30bbaffd90f7`.
Target **0.22.0 / minor** makes bare `handoff` request the same save, commit,
push and verification as `handoff + git sync`. The maintainer selected this
requirement on December 12, 2026. `handoff only` requests a local save.
[Published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.21.2) ·
[Publisher instructions](AGENTS.md#git-synchronization-ritual)

The shared policy and managed instructions apply this requirement in both
lanes. ADR-0013 edition 2 retains the local records transaction and assigns
Git sync to its own authority. Its confirmation records the previous prompt
default. Acceptance for this scope requires equal outcomes for both sync
prompts, a local-only control, and visible blockers when Git sync cannot
complete. Existing adopters reconcile through the normal reviewed update.
Continuation storage, native activation, Backplane and publication are outside
this scope.
[Handoff policy](docs/engineering/verification-policy.md#handoff-and-resume) ·
[Continuation decision](docs/decisions/ADR-0013-002-verify-the-live-lite-continuation.md#decision-and-design) ·
[Versioning policy](docs/versioning.md#plan-releases-from-their-governing-work)

The wheel resource check and installed adopter configuration probes passed
for both ADR policy access modes. Focused configure, freshen and local records
handoff tests passed.

### 0.22.0 release preflight

On December 13, 2026, four fresh Codex CLI 0.177.3 sessions used the publisher
handoff instructions and policy in disposable projects with local bare remotes.
Both sync prompts saved the validation result and next action, committed only
the continuation and verified matching remote tips (`255e0af`, `20e693c`).
The local-only session read back the edit without moving either tip. A rejecting
pre-receive hook left the continuation committed locally at `c4ccce9` and the
remote at `47da5e7`. Codex reported the rejection. These were fixture commits.

Both [standard](uv.lock) and [standalone](baselines/xplane/uv.lock) locks
advanced [filelock](https://pypi.org/project/filelock/4.5.3/) to 4.5.3.
The all-group uv checks found no further updates. OSV found no advisories
in 75 external packages per lock. [Python releases](https://www.python.org/ftp/python/)
confirmed 3.14.11 and 3.12.16 under the existing N-1 and embedded policies.
Standalone checks passed. GitHub stable releases matched uv 0.13.15,
checkout 7.0.1, setup-uv 10.4.2 and all [bundle pins](bundle.json).
The publisher still loads the 0.20.0 marketplace. Backplane remains deferred.

All 60 focused Codex tests passed with 78% combined coverage of the five
Codex modules (60% in the native adapter). Ruff C901 and Lizard passed
after extracting five operations (1,361 functions, maximum 20). All 43
checker tests, deptry and Import Linter passed. The Cosmic Ray fixture
reported two kills and two survivors with normal workers.
Interrogate failed at 68.5% against 80% for src/gzlite. Vulture retained
11 candidates. Bandit reported 59 low findings including subprocess calls
and a pipe assertion, and one previously reviewed medium YAML finding.
Cognitive scoring remains **DEFERRED / UNKNOWN** at ceiling 15.
Acceptance is conditional. The maintainer authorized publication on December 13.

## Selected 0.21.2 scope — publisher major-release PRD guard

Published baseline **0.21.1** at `c532bf5915f307b0b1126bdd8f09da702b5dac84`.
Target **0.21.2 / patch** makes the publisher's existing PRD requirement
enforceable at the tagged candidate. The guard validates the version-specific
reference and document. The maintainer owns acceptance of the PRD's contents.
The patch includes the uv refresh, the two-lock dependency refresh, and a
session-start notice for pending publisher releases. The maintainer authorized
publication on December 12, 2026. The release commit sets all version mirrors.
[Published baseline](https://github.com/tvproductions/gzlite/releases/tag/v0.21.1) ·
[0.21.2 release record](https://github.com/tvproductions/gzlite/releases/tag/v0.21.2) ·
[Versioning policy](docs/versioning.md#plan-releases-from-their-governing-work)

Acceptance requires a major with a matching committed PRD to pass, and
missing, uncommitted, example-only or wrong-version PRDs to fail. Existing
pre-1.0 release checks continue to pass. Authoring the actual 1.0.0 PRD,
automating other adoption checks, and the lite continuation redesign remain
separate work.
[Release guard](docs/engineering/release-guards.md) ·
[Adoption acceptance scope](#make-adoption-acceptance-independently-inspectable)

### 0.21.2 release preflight

The 13 release-integrity tests passed, with 81% combined statement and branch
coverage for the guard in that focused run. Ruff C901, the Lizard contract
(1,200 functions, maximum 20), all 43 checker tests, deptry and Import Linter
passed. The Cosmic Ray fixture recorded two kills and two survivors and passed
its worker outcome controls. OSV found zero known advisories and zero skips in
each 75-package lock. The standalone X-Plane gate passed on managed 3.12.16.

Interrogate reported 70.3% against 80%, up from 70.0% at the published baseline.
The 11 Vulture candidates and 51 Bandit findings match that baseline, including
the reviewed YAML-loader finding. Cognitive measurement is **DEFERRED / UNKNOWN**
at ceiling 15. Report release acceptance as conditional.
[Starter gates](docs/engineering/verification-policy.md#starter-checkout-gates) ·
[Cognitive deferral](docs/engineering/cognitive-integration.md#starter-wide-qualification-deferral)

### December 12, 2026 uv maintenance

The patch also restores the starter's latest-stable tooling baseline
with uv and uv_build 0.13.15. Publisher CI and both adopter recipes select
the new uv. The root and example build backends and the X-Plane tooling lock
select the new uv_build. The executable floor remains `>=0.13.5`.
[Astral release](https://github.com/astral-sh/uv/releases/tag/0.13.15) ·
[uv_build](https://pypi.org/project/uv-build/0.13.15/) ·
[Standard lock](uv.lock) · [X-Plane lock](baselines/xplane/uv.lock)

- Managed CPython 3.14.11 and 3.12.16 remain the latest patches in their
  approved families. Upstream's latest stable family is 3.15, at 3.15.3.
  uv 0.13.15 provisioned both selected patches from an empty macOS ARM64
  installation directory. Its built-in URLs and hashes match the prior
  override and Astral's build 20261211 for macOS ARM64, Linux x64 and
  Windows x64. The starter drops both overrides. All three uv archive
  hashes match the recipes. The Python change is in provisioning, with no
  consumer for `annotationlib` or bounded executor submission in this scope.
  The simulator's embedded runtime remains host-owned and unverified.
  [CPython releases](https://www.python.org/downloads/) ·
  [Astral catalog](https://github.com/astral-sh/uv/blob/0.13.15/crates/uv-python-managed/download-metadata.json) ·
  [Managed build](https://github.com/astral-sh/python-build-standalone/releases/tag/20261211) ·
  [Python 3.14 notes](https://docs.python.org/3.14/whatsnew/3.14.html)
- The official registry comparison covered all 76 distinct registry packages
  across the two locks. Only the X-Plane uv-build entry needed a version
  update. The checkout and setup-uv Actions match their stable release pins.
  The bundled Superpowers 7.1.0, gz-skills 0.16.0 and deferred Backplane 0.4.0
  match their latest stable tags and full revisions. Publisher native rebinds
  follow their separate discovery procedure.
  [Checkout](https://github.com/actions/checkout/releases/tag/v7.0.1) ·
  [setup-uv](https://github.com/astral-sh/setup-uv/releases/tag/v10.4.2) ·
  [Bundle](bundle.json) · [Native discovery](docs/structure.md#native-development-skills)

- Both locks passed `uv lock --check` with uv 0.13.15 and 0.13.5. The standard
  lock stayed byte-identical. Clean all-group syncs and the standalone X-Plane
  check passed on the provisioned runtimes. OSV reported zero known advisories
  and zero skips for 75 hashed requirements in each lock. uv verified the
  installed package hashes.
- The full local hook gate passed with uv 0.13.15. Unittest ran 456 tests with
  two skips. Bundle and resource checks, published release integrity, the
  starter and example builds, and installed distribution verification passed.
  The starter also built with uv 0.13.5. Exact-candidate hosted CI and release
  acceptance remain pending.
  [Starter gates](docs/engineering/verification-policy.md#starter-checkout-gates)

### December 12, 2026 lock refresh

The next update pass found two stable releases published after the uv
maintenance check. Both locks advance virtualenv 21.17.4 → 21.17.5 and
python-discovery 1.9.11 → 1.9.12. virtualenv fixes an explicit `venv` creator
fallback and csh/tcsh activation behavior. python-discovery avoids listing
every entry when checking whether a PATH directory is empty. Both releases
support the selected CPython patches. The other tool and bundle pins matched
their latest stable releases. Both managed runtime pins matched the latest
patches in their approved families.
[virtualenv 21.17.5](https://github.com/pypa/virtualenv/releases/tag/21.17.5) ·
[python-discovery 1.9.12](https://github.com/tox-dev/python-discovery/releases/tag/1.9.12) ·
[Standard lock](uv.lock) · [X-Plane lock](baselines/xplane/uv.lock)

Python 3.14's `Path.info` can reuse file-type information from `iterdir`.
This update avoids directory enumeration in upstream discovery, and sharing
that API in baseline checks would exceed the standalone 3.12 requirement.
[Python 3.14 pathlib](https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.info)

- uv 0.13.15 resolved both complete locks. The all-group outdated checks
  found no newer selections, and both locks passed `uv lock --check` with
  uv 0.13.15 and 0.13.5. Both project environments synced successfully. OSV
  reported zero known advisories and zero skips across 75 requirements per lock.
- The focused probes passed for managed CPython 3.14.11 and 3.12.16. They
  exercised lookup past an empty PATH directory, creation with the explicit
  `venv` creator, and csh activation and restoration with multiline variables.
  The standalone X-Plane gate passed in a clean synced environment.
- The full hook gate passed. Unittest ran 456 tests with two skips. Bundle
  and resource checks, published release integrity, the package build, and
  isolated installed distribution verification passed. Exact-candidate hosted
  CI and embedded XPPython3 verification remain pending.
  [Starter gates](docs/engineering/verification-policy.md#starter-checkout-gates)

## Selected 0.21.1 scope — dependency maintenance

Published on December 12, 2026 at `c532bf5915f307b0b1126bdd8f09da702b5dac84`.
All three hosted jobs passed for the tag. Codex CLI 0.177.3 found all 37
pinned skills at the root and in `src/` of a disposable macOS ARM64 checkout.
The outside checkout's discovery stayed the same.
[Release notes](https://github.com/tvproductions/gzlite/releases/tag/v0.21.1) ·
[Exact-commit CI](https://github.com/tvproductions/gzlite/actions/runs/48957758095)

Published baseline **0.21.0** at `aff97bc0e6443e22cc68496576222fa662acdfc8`.
Target **0.21.1 / patch** corrects stale dependency and component selections
under the existing baseline policy. The scope includes both locked Python
baselines, current Astral managed builds, the upstream Superpowers pin, and
the published snapshots needed to migrate to this patch.
[Published release](https://github.com/tvproductions/gzlite/releases/tag/v0.21.0) ·
[Maintenance policy](docs/engineering/python.md#periodic-dependency-freshness-review)

Acceptance requires clean managed provisioning, both baseline gates, stable
locks and vulnerability checks, catalog and installed artifact verification,
and qualification of the changed Superpowers combination. Publisher native
rebinds and the continuation review have separate scope.
Backplane stays deferred. Exact-candidate hosted CI and native evidence
are required for release acceptance.

### December 12, 2026 maintenance evidence

- Both uv locks moved filelock 4.5.0 → 4.5.1, grimp 3.20 → 3.21, and
  virtualenv 21.17.3 → 21.17.4. Universal all-group trees, including the
  standard verification extra, reported no newer stable selections after
  resolution. Both hashed lock exports had 75 registry requirements and
  pip-audit 2.10.1 reported zero known OSV advisories for each. Hashes were
  present in the audit inputs, and uv verified them during installation.
  [Standard lock](uv.lock) · [X-Plane lock](baselines/xplane/uv.lock) ·
  [filelock](https://pypi.org/project/filelock/4.5.1/) ·
  [grimp](https://pypi.org/project/grimp/3.21/) ·
  [virtualenv](https://pypi.org/project/virtualenv/21.17.4/)
- CPython 3.14.11 remains the newest patch in the approved N-1 family (the
  newest stable upstream release is 3.15.3). CPython 3.12.16 remains the newest patch
  in the standalone X-Plane family. Both clean macOS ARM64 environments
  provisioned Astral build 20261211 from metadata commit
  `842fd50e899158d2430aecbea1e4801f0c8d1c24` and imported
  `ctypes`, `sqlite3` and `ssl`. Both patches' macOS ARM64, Linux x64 and
  Windows x64 metadata digests match the release assets. The GZ Lite
  maintainer will revisit the override when the next stable uv ships.
  [CPython releases](https://www.python.org/downloads/) ·
  [Astral metadata](https://github.com/astral-sh/uv/pull/23707) ·
  [Managed build](https://github.com/astral-sh/python-build-standalone/releases/tag/20261211)
- uv and uv_build 0.13.14, Ruff 0.17.7, ty 1.4.0, pre-commit 4.7.0, PyYAML
  6.0.4, checkout v7.0.1 and setup-uv v10.4.2 match their stable upstream
  versions. Retain the uv minimum of 0.13.5. The 3.14-only annotation and
  compression APIs have no consumer in this pin refresh, and the 3.12
  baseline cannot use them.
  [uv](https://github.com/astral-sh/uv/releases/tag/0.13.14) ·
  [Checkout](https://github.com/actions/checkout/releases/tag/v7.0.1) ·
  [setup-uv](https://github.com/astral-sh/setup-uv/releases/tag/v10.4.2) ·
  [Python 3.14 notes](https://docs.python.org/3.14/whatsnew/3.14.html)
- Superpowers v7.1.0 peels to `522986dabe61efd8bee711a6ffe30df679cf6195`.
  The exact-tag review covered design and branch behavior, Codex and Claude
  manifests, and OpenCode adapter changes. Explicit project instructions
  supply the main-branch choice. The TDD and verification skills are
  byte-identical to v7.0.2. The upstream session-start shell tests passed on
  macOS (Linux-only process counting skipped), as did five OpenCode source
  suites covering bootstrap, hooks and skill registration. gz-skills v0.16.0
  and Backplane v0.4.0 still match their official tags. This starter publishes
  the catalog and has no adopted GZ Lite pin. The tracked Codex and Claude
  publisher bindings point to earlier immutable catalogs. Live host discovery
  of the candidate and embedded XPPython3 behavior remain unverified.
  [Superpowers release](https://github.com/obra/superpowers/releases/tag/v7.1.0) ·
  [gz-skills release](https://github.com/tvproductions/gz-skills/releases/tag/v0.16.0) ·
  [Backplane release](https://github.com/tvproductions/superpowers-backplane/releases/tag/v0.4.0) ·
  [Exact-source policy](docs/decisions/ADR-0001-001-qualify-exact-component-combinations.md)
- Both `uv lock --check` runs passed with uv 0.13.14 and 0.13.5. All four
  hooks passed through `uv run --locked pre-commit run --all-files` on
  the refreshed 3.14.11 build. The isolated standalone X-Plane verifier
  passed on the refreshed 3.12.16 build. The Import Linter contract passed
  with grimp 3.21. Bundle validation, wheel resource parity, the local
  release guard, `uv build --no-sources`, and the isolated installed
  distribution checks passed. Package/runtime and both plugin manifests
  agree with the 0.21.0 preparatory baseline.
  [Checkout gates](docs/engineering/verification-policy.md#starter-checkout-gates)

## Selected 0.21.0 scope — dependency maintenance and handoff routing

Published baseline **0.20.2** at `fe9e8a409f03a69888bf6b6be0532d461d0a0d90`.
Published **0.21.0 / minor** at `aff97bc0e6443e22cc68496576222fa662acdfc8`.
All three publisher CI jobs passed for the tagged commit.
[Release](https://github.com/tvproductions/gzlite/releases/tag/v0.21.0) ·
[Exact-commit CI](https://github.com/tvproductions/gzlite/actions/runs/48860944499)

gz-skills 0.16.0 added adopter-facing `handoff` and `resume` routing. This
release kept a bare handoff local by default and honored explicit project or
user sync authority. It clarified when agents use the owning maintenance or
correction workflow and when they enter design.
[Handoff and resume](docs/engineering/verification-policy.md#handoff-and-resume) ·
[Workflow routing](docs/architecture.md#choose-the-workflow-that-owns-the-request)
Include the December 11 refresh of both Python locks and the CPython 3.14.11 download
metadata. Include the maintainer's Astral-only distribution requirement for
project-selected Python in both lanes, with provenance checks in adoption
acceptance. Keep the existing Python families, uv floor, and XPPython3 host
boundary. [Distribution policy](docs/baseline-policy.md#python-distribution)
Include the maintainer's request to reduce repeated status and receipts in both
lanes. Verify that the adopter instructions deliver the evidence rule and that
approvals, failed results, and exact-candidate acceptance remain traceable.
[Evidence policy](docs/engineering/verification-policy.md#record-decisions-and-evidence-once)

On December 11, four focused adoption and resource tests passed, and the
built wheel instructions and sdist policy matched their sources. In one
read-only Codex CLI 0.177.1 trial per policy version, both versions kept
a failed distribution gate blocking and retained a fault report consumed
by a comparison tool. The revised guidance reused a sufficient existing
release-scope entry for routine maintenance. The previous guidance called
for a separate receipt. This trial exercised decisions on invented inputs.

Also on December 11, a matched read-only Codex CLI 0.177.1 trial with the
same gz-skills 0.16.0 source covered eight routing, handoff, and resume cases.
Both instruction versions selected the expected scope and authorization.
The revised version used explicit project guidance for the local handoff
default and for entering design. The trial made no repository changes.

Maintenance acceptance requires both locked Python gates, fresh managed
provisioning, catalog and wheel checks, and exact-source review of the
handoff workflow and unchanged ADR procedure. Release acceptance also needs
native evidence for the exact candidate, exact-commit CI and the release
mirrors. The release commit sets the 0.21.0 mirrors and dates its changelog
entry. Backplane adoption and additional harness work remain deferred.
[Maintenance evidence](docs/evidence/2026-12-11-dependency-maintenance.md) ·
[Versioning procedure](docs/versioning.md#preparing-and-publishing-a-release)

### Selected 0.21.0 addition — verified lite continuation

Give a lite adopter one selected live continuation that both `handoff` and
`resume` can verify. The maintainer approved the workflow design, ADR-0013
edition 2 and the 0.21.0 release. Candidate acceptance requires an installed
round trip for both selection types, stale-writer rejection, journal recovery
and qualification against the selected gz-skills routing source.
[Approval evidence](docs/decisions/ADR-0013-002-verify-the-live-lite-continuation.md#approval-evidence) ·
[Implementation plan](docs/superpowers/plans/2026-12-11-live-lite-continuation.md)

The December 11 preparatory commit `4226eb522e8f5259f1bd7a28598271b816881c94`
passed the checkout gate, catalog and resource checks, and source and installed
distribution checks. All 27 installed records tests passed on macOS ARM64 with
CPython 3.14.11 and uv 0.13.9. The wheel SHA-256 is
`446ebd4d6db10338be4019e7836c91a345e56423da34d1e083acba4c4866b28c`.
The independent review's fenced Markdown and Git branch identity findings
have passing regression tests.
Publisher Linux CI and the Windows x64 wheel run passed for that SHA. Windows
ran the same wheel digest with CPython 3.14.11 and uv 0.13.14.
[Publisher CI](https://github.com/tvproductions/gzlite/actions/runs/48858007929) ·
[Windows qualification](https://github.com/ahuimanu/gz-starter-bootstrap-qualification-20261121/actions/runs/48858017509)

Fresh Codex CLI 0.177.1 sessions used the exact gz-skills 0.16.0 handoff source.
The scoped fixture saved and resumed the same target and revision, honored
the named checkpoint, and stopped on a missing selector. The default sandbox
blocked access to the Git-private lock. An invocation-only profile enabled
the fixture's journal directory and blocked writes to other Git paths and
outside the worktree.
[Adopter procedure](docs/adoption-workflow.md#select-the-live-lite-continuation)

Release analysis of the continuation code passed Ruff C901, Lizard
(1,193 functions, maximum 20), deptry, Import Linter and the 43 checker tests.
The standard lock's OSV audit found no known vulnerabilities. The Cosmic Ray
compatibility fixture produced two kills and two survivors with its outcome
controls. Interrogate remains below its measured threshold at 70.0% during
preparation. Vulture candidates and the existing Bandit YAML-loader finding
remain visible. Cognitive measurement remains **DEFERRED / UNKNOWN**.
[December 10 findings](docs/evidence/2026-12-10-dependency-maintenance.md#release-analysis-and-limits)

<a name="pending-0202-scope--uv-build-and-ci-refresh"></a>

## 0.20.2 patch — uv build and CI refresh

Published baseline **0.20.1** at `470f29f7cf5c2e2f4215f444d1ac359cb90f7ae1`.
The **0.20.2** patch refreshes the build backend, publisher CI reference, and
adopter runner archives to Astral's stable uv 0.13.14. The CPython 3.14.11
provisioning override stays in use until a stable uv catalog includes the
managed download. Both locked baselines, installed artifact checks, and clean
adopter provisioning passed in maintenance. The maintainer authorized
publication and synchronization. Additional harness work remains deferred.
[uv release](https://github.com/astral-sh/uv/releases/tag/0.13.14) ·
[Provisioning guidance](docs/project-configuration.md#provision-managed-cpython-31411) ·
[Maintenance evidence](docs/evidence/2026-12-10-uv-0.13.14-maintenance.md) ·
[Release handoff](docs/handoffs/2026-12-10-gzlite-0.20.2-release-handoff.md)

<a name="pending-0201-scope--managed-runtime-and-lock-maintenance"></a>

## 0.20.1 patch — Managed runtime and lock maintenance

Published baseline **0.20.0** at `f96c1af578ea826b1eb9cb60d5d136af9e44d00f`.
The **0.20.1** patch completes the managed CPython 3.14.11 follow-up from the
0.20.0 handoff, refreshes both locks, and corrects the uv archive checksums in
both adopter CI recipes. The accepted candidate passed the baseline gates,
pinned artifact checks, and clean provisioning on macOS, Linux, and Windows.
The maintainer authorized publication on December 10. The tagged release
commit sets the 0.20.1 mirrors. Additional harness work remains deferred.
[Maintenance handoff](docs/handoffs/2026-12-10-gzlite-0.20.1-maintenance-handoff.md) ·
[Acceptance evidence](docs/evidence/2026-12-10-dependency-maintenance.md#patch-acceptance)

## Selected 0.20.0 scope — Codex migration readiness

Published baseline **0.19.0** at `300fdf596d9109bc78a12272b458358e31162a9f`.
Target **0.20.0 / minor** adds an explicit native preparation option to
the existing Codex migration workflows. It addresses the observed publisher
catalog switch that left the project without its selected skills. The
[migration design](docs/superpowers/specs/2026-12-02-codex-migration-readiness-design.md)
and [approved ADR-0011 edition 1](docs/decisions/ADR-0011-001-verify-codex-before-accepting-a-migrated-binding.md)
govern this work. The maintainer approved the ADR and authorized release on
December 8, 2026.

Preserve file-only compatibility, fingerprint
review, project authority and release pins. Acceptance requires the old-only
and empty cache cases, a blocked preparation, a reached rollback case, a clean
retry, and the outside-project control. Record the tested Codex CLI and exact
input revisions. Include the compatible tooling maintenance planned for the
unpublished 0.19.1 patch and recheck both baselines against current stable
releases. Direct desktop startup and adopter rollout remain independent.
[Native verification and rollback evidence](docs/evidence/2026-12-08-codex-migration-readiness.md) ·
[Release evidence](docs/evidence/2026-12-08-0.20.0-preparation.md)

## Selected 0.19.0 scope — Lite management records

The maintainer selected **0.18.2 → 0.19.0 / minor** and separately authorized
the release commit and publication on December 3, 2026. The preceding
published baseline is `v0.18.2`
at `d0445f7a41153415d01c5f0b803117c3b1261546`.
[ADR-0005 edition 3](docs/decisions/ADR-0005-003-own-lite-management-records-in-the-starter.md) ·
[Approved feature design](docs/superpowers/specs/2026-11-22-lite-records-adoption-design.md) ·
[Implementation plan and host evidence](docs/superpowers/plans/2026-12-03-lite-records-adoption.md#implementation-checkpoint)

- **Included:** the installed `gzlite records init`, `check`, `render` and
  `recover` commands for the six root Markdown files and six JSON sidecars
  in `.gzlite/records/`. Brownfield adoption verifies a reviewed migration,
  one record per published changelog entry, a durable archive and recovery
  from interrupted writes. Include the published 0.18.2 migration snapshot.
- **Acceptance:** verify the checkout and exact installed artifact, with
  macOS ARM64 and Windows x64 greenfield, brownfield, provenance and
  interruption cases, plus hosted Linux publisher CI. Verify existing
  configure, migrate, freshen and verification behavior and retain actual
  platform and deeper-analysis limits.
- **Separate scope:** typed commit records, Issue Artifacts, lite-to-heavy
  transfer, native Backplane activation and real-adopter rollout.
- **Compatibility and publication:** existing records and release identities
  are preserved through reviewed transfer. The release commit aligns the
  0.19.0 mirrors and dates its changelog. The published release records
  the exact tagged candidate and hosted results.
  [Release preflight](docs/evidence/2026-12-03-0.19.0-preparation.md) ·
  [Post-release handoff](docs/handoffs/2026-12-03-gzlite-0.19.0-post-release-handoff.md)

## Selected 0.18.2 scope — Codex skill picker label

Target **0.18.1 → 0.18.2 / patch** for the adopter update skill delivered
under [ADR-0009](docs/decisions/ADR-0009-001-ship-the-update-skill-as-a-plugin.md).
Use **GovZero Update GZ Lite** in the Codex picker, with `gzl-update` as the
invocation identifier. Acceptance requires a fresh Codex skill listing
with that label and matching metadata in the wheel. The patch also adds the
published 0.18.1 migration snapshot. The maintainer authorized publication
on December 3, 2026. Native rollout has separate scope.
[Release preflight](docs/evidence/2026-12-03-0.18.2-preparation.md)

## Selected 0.18.1 scope — adopter update verification

Published **0.18.0 → 0.18.1 / patch**. This release corrects the update procedure
after Framewright's managed migration passed while the ordinary Codex profile lacked the new
marketplace snapshot. [Observed migration and recovery](docs/handoffs/2026-12-02-gzlite-post-release-handoff.md#framewright-migration-and-remaining-adoption-checks)

Keep the `freshen` status values and file-only scope. Explain what `current`
covers, require fresh native discovery before closing an update, and document
the existing targeted Codex marketplace refresh for the missing snapshot case.
The correction follows [ADR-0009](docs/decisions/ADR-0009-001-ship-the-update-skill-as-a-plugin.md).
Keep component pins and installation authority unchanged. Acceptance requires a
public CLI regression, the plugin skill and wheel copy to agree, and the
checkout and installed-artifact gates to pass. Adopter rollouts and publication
remain separate. [Implementation plan](docs/superpowers/plans/2026-12-02-adopter-update-verification.md)

The checkout and installed gates passed, and all three hosted jobs passed on
release commit `c8ca6c40b5e12dc73d0a204b5d038623466a3b07`.
[Verification](docs/superpowers/plans/2026-12-02-adopter-update-verification.md#verification) ·
[Published release](https://github.com/tvproductions/gzlite/releases/tag/v0.18.1)

## Selected 0.18.0 scope — POSIX adopter CI

Published baseline **0.17.0** at `1c8844eb8c7f092ffaf3a70dee0a565ed3051810`.
Pending target **0.18.0** adds a compatible runner combination for ordinary
single-project Python 3.14 adopters in both lanes. The Framewright migration
report identified the gap. [ADR-0010 edition 1](https://github.com/tvproductions/gzlite/blob/30427c5581e51d98cb6811907b911dd8a189d034/docs/decisions/ADR-0010-001-support-a-posix-adopter-ci-recipe.md)
governs the recipe, diagnostic and migration guidance.

Acceptance requires both packaged recipes to pass the installed verifier,
changed recipes that bypass a gate to fail, and `freshen` to preserve adopter
workflows. For the POSIX recipe, capture success and a visible gate failure on
hosted macOS and Linux for the exact event SHA. Framewright's workflow rollout,
arbitrary runner sets, other Python project shapes and unrelated roadmap work
have separate scope.

See the [implementation plan](docs/superpowers/plans/2026-12-02-posix-adopter-ci.md)
for progress and evidence.

## Selected 0.16.0 plugin delivery scope — December 1, 2026

Published **0.15.0** at `417808a4f89d9b89f8610160b7a50780187bb126` (tag
`v0.15.0`) advances to **0.16.0 / minor**. On December 1, 2026 the maintainer
selected this change as its own release. Governing work is
[ADR-0009](docs/decisions/ADR-0009-001-ship-the-update-skill-as-a-plugin.md):
ship `gzl-update` as the `gzlite` plugin in the release's own marketplace
instead of copying it into adopters.

- **Outcome and gate:** both catalogs list `gzlite` from `./plugins/gzlite`;
  `configure` activates it and writes no skill copy; `migrate` and `freshen`
  remove unedited copies, save edited ones under `.gzlite/migrated/` and refuse
  duplicate discovery; `gzlite run-opencode` exposes the wheel's plugin skills;
  plugin manifest versions join the release mirror check. Tests pass through the
  public CLI and installed wheel, and fresh-session discovery is recorded
  separately for Claude Code, Codex CLI and the OpenCode launcher.
- **Excluded:** publishing gzlite to PyPI, an OpenCode JavaScript adapter, the
  lite records, and the strict-hexagonal checker.
- **Compatibility:** adopters gain a `gzlite@gzlite-0-16-0` activation and lose
  the copied skill through a reviewed fingerprint. A plain `opencode` launch no
  longer sees the skill. Version mirrors stay at 0.15.0 until the authorized
  release commit.
- **Evidence:** Code and installed-artifact checks pass. Fresh Claude Code and
  Codex CLI processes discover the project-installed skill. Codex resolves the
  relative Git marketplace source, and OpenCode discovers the skill from the
  installed wheel. [Native discovery evidence](docs/evidence/2026-12-01-0.16.0-plugin-discovery.md)
- **Publisher binding:** Codex and Claude select the released catalog.
  OpenCode selects the same upstream pins. The publisher development links
  have been retired. Creating a tracking issue requires separate authority.
- **Publication:** [GZ Lite 0.16.0](https://github.com/tvproductions/gzlite/releases/tag/v0.16.0)
  at `887d5363f44fbb33043138f9a5c347e6b5829705`.

## Selected 0.15.0 adopter migration scope — November 30, 2026

Published **0.14.1** at `a1992c659d15ee5b5c7f97ec0cb5989a216c5c58` advances to
**0.15.0 / minor**. The maintainer approved
[adopter migration completion](docs/superpowers/specs/2026-11-30-adopter-migration-completion-design.md)
as the 0.15.0 deliverable under
[#19](https://github.com/tvproductions/gzlite/issues/19).
Configure a new adopter, migrate a recognized legacy lock, and freshen an
existing GZ Lite adopter through the wheel. Verify the new instruction path,
preserved edits, collision handling and a write-free repeat. Defer the proposed
planning note in the generated adopter instructions and the lite management
records to separate work. The existing planning requirements still apply.

## Selected 0.14.0 minor scope — gzlite rename and tool move, November 27, 2026

The maintainer approved the [design](docs/superpowers/specs/2026-11-27-gzlite-rename-and-tool-split-design.md)
on November 27, 2026. Published baseline **0.13.0** advances to **0.14.0 / minor**:
gz-starter becomes **gzlite**, a permanent tier (Superpowers + Superpowers Backplane +
gz-skills + one tier package per language) rather than a stage before gzkit. The
release covers the rename, tool move, and the associated release safeguards.
Included: the rename across repository,
distribution, CLI, marketplace, state folder and skill prefix, plus the new commands
`migrate`, `freshen`, `project-settings`, `portability`, `vendor` and `catalog check`.
The [release-integrity tasks](docs/superpowers/plans/2026-11-27-gzlite-0.14.0.md#task-14-guard-1--adopters-pin-only-tagged-releases)
enforce release provenance for adopters and for the publisher. The producer
checks, review corrections and installed adopter-bridge evidence
are recorded in the [0.14.0 candidate receipt](docs/evidence/2026-11-28-0.14.0-release.md).
Live repository rules have a separate approval and evidence path.

The published **0.14.1 patch** selects gz-skills v0.15.0 and reconciles the
three renamed skills in adopter guidance and migration. The companion release
retires its bundled Python tools and retains the OpenCode 2.x adapter and test.
See the [post-release handoff](docs/handoffs/2026-11-28-gzlite-0.14.1-post-release-handoff.md)
for the exact release revision, verification and next steps. The separate
gzglite 0.1.0 tier follows.

The skill prefix is `gzl-` (and `gzgl-` for the Go tier), which supersedes the approved
`gzt-` design below; `update-gz-template` becomes `gzl-update`. The rename is tracked in
[#19](https://github.com/tvproductions/gz-starter/issues/19). The tool move is tracked
in [#20](https://github.com/tvproductions/gz-starter/issues/20) and decided in
[ADR-0008](docs/decisions/ADR-0008-003-tools-move-to-tier-packages.md).

The ADR-0005 lite records and the strict-hexagonal checker and takeover path
(ADR-0006 follow-up) remain separate work after the adopter migration. The
strict-hexagonal follow-up moved from its provisional **0.16.0** target to
**0.17.0** when 0.16.0 was selected for plugin delivery on December 1, 2026.

### Go tier package (gzglite)

Tracked in [#21](https://github.com/tvproductions/gzlite/issues/21).

## Selected 0.13.0 minor scope — versioned native marketplace name, November 27, 2026

The maintainer selected **0.13.0 / minor** on November 27, 2026. It carries the
unreleased 0.12.2 dependency refresh below. The native catalog is now named
after each release (`gz-starter-0-13-0`), so plugin IDs change once per upgrade.
See [the update note](docs/updating.md#versioned-native-marketplace-name).

## Selected 0.12.2 patch scope — dependency maintenance, November 23, 2026

Published baseline **0.12.1** at
`a1c3550eac441b0a7beaddc66fb00c58ce0f1e6a` advances to **0.12.2 / patch**
for the maintainer-invoked dependency refresh. Restore the existing
latest-stable tooling commitment across the standalone standard and X-Plane
baselines. Refresh the two locks and reconcile the starter version mirrors.
The [maintenance receipt](docs/evidence/2026-11-23-dependency-maintenance.md)
records the official inventory, owning verification and remaining limits.

Acceptance requires reproducible locks, the starter checkout gate, standalone
X-Plane checks, changed-tool controls and audits of both locked exports.
Keep the approved Python families, embedded-host boundary and adopter contract.
The separately scoped 0.13.0 skill rename awaits integration and qualification.
Publication remains pending separate authorization and exact-source acceptance.

## Published 0.12.1 scope — starter state directory correction, November 21, 2026

Published baseline **0.12.0**, immutable source
`7303deff043231d8bcbb789e52efdbdde6b7e2f0` → published **0.12.1 / patch**,
explicitly classified by the maintainer. Correct starter state storage from
`.skills-first/` to the maintainer-selected `.gz-starter/`, and deliver the
mandatory migration directive to both adopter lanes. Preserve the existing
adoption format, provenance, local modifications and native activation scope.

The maintainer approved the revised
[design](docs/superpowers/specs/2026-11-21-starter-state-directory-design.md)
with “design approved” in this conversation. The
[implementation plan](docs/superpowers/plans/2026-11-22-starter-state-directory.md)
is ready for review. Included work: new-path helper/verifier behavior, safe
legacy-state detection, reviewed existing-adopter migration guidance, authored
instructions/update skill, generated resources, owning regressions, installed
proof and synchronized version mirrors. The save point includes the
implementation and candidate mirrors. The [candidate receipt](docs/evidence/2026-11-22-0.12.1-candidate-acceptance.md)
records the completed release gates and publication.

Acceptance requires meaningful preservation/negative controls, all three helper
host selections, correct local ADR references, the required repository gate and
clean installed behavior. Prove directory-only relocation separately from a
completed template upgrade; preserve unrelated legacy-directory contents and
fail on recognized legacy/dual state. Repeat source-bound macOS/Windows hosted
qualification for the changed verifier inputs. Missing hosted proof remains
UNKNOWN and blocks patch acceptance, independently of cognitive deferral.
Exclude a new migration CLI, automatic real-adopter changes, unrelated naming
cleanup and native updates. The maintainer separately authorized publication
and the two-baseline filelock refresh required for release acceptance.
Retain conditional cognitive/host limits. Existing 0.12.0 and earlier tags
remain immutable.

## Next minor scope — starter-owned skill prefix, November 22, 2026

The maintainer approved `gzt-` for starter-owned skills and the rename to
`gzt-update-template`. Superseded on November 27, 2026: the prefix is `gzl-` and the
skill is `gzl-update`, delivered in 0.14.0 (see the 0.14.0 scope above). Published **0.12.1** at
`a1c3550eac441b0a7beaddc66fb00c58ce0f1e6a` advances to **0.13.0 / minor**. The rename
requires reconciliation of a published skill ID and managed path.

The [approved design](docs/superpowers/specs/2026-11-22-starter-skill-prefix-design.md)
and [implementation plan](docs/superpowers/plans/2026-11-22-starter-skill-prefix.md)
cover canonical discovery, safe legacy conflicts, reviewed adopter migration,
installed artifacts and exact-source native discovery. Existing project edits,
provenance and native activation remain protected. The implementation and
0.13.0 version mirrors are in a local checkout and await integration and
qualification. New skills, upstream
renames, automatic adopter changes and publication are outside this scope.

## Selected 0.11.6 scope — locked Python eval correction, November 21, 2026

Published baseline **0.11.5** at `0d3be366bc3048ed123d36dd6af93ad4d8850b80`
→ published **0.11.6 / patch**. The instruction-delivery intent audit found that
both fresh ADR actors called the virtual-environment interpreter directly
while fulfilling the case's approval requirement. Correct the project-owned
eval to grade the existing locked Python rule from saved traces in every case.
Retain the task rubric, historical receipts and the Git assertion-order CLI
contract. The [eval protocol](docs/evidence/2026-11-21-instruction-delivery-evals.md#locked-python-workflow-replay)
records the controls and replay.

Acceptance requires fixed positive, negative and missing-evidence controls,
replay of archived pilot and intent-audit traces, unchanged Git order
observations, checker tests and synchronized version mirrors. The scope
preserves adoption and runtime policy. The
[release receipt](docs/evidence/2026-11-21-0.11.6-release.md) records completed
local and hosted verification and publication. New model trials remain open.
The 0.12.0 bootstrap proposal stays approval-gated.

## Selected 0.11.5 scope — dependency maintenance, November 21, 2026

Published baseline **0.11.4**, immutable source
`75f0d83d1b7f4b073d31b06c85cdb20c6ef0cd63` → published **0.11.5 / patch**.
The maintainer invoked `gzs-update-dependencies` from clean main
`ec5b2f1379c0bcfe46d8850c0b02dcf4ef297dad`. Restore the existing latest-stable
tooling commitment in both baselines with a compatible development-tool refresh.
The scope preserves the public adoption contract, Python families, activation
choices and routine hooks. The proposed **0.12.0** bootstrap correction
remains separately approval-gated.

Included: update coverage, certifi, decorator, PyYAML and virtualenv, verify both
locked environments and changed-tool consumers, and reconcile starter version
mirrors and packaged resources. Local acceptance requires repeatable locks,
complete locked security audits and the full integration gate. Record results
and remaining host limits in the
[maintenance receipt](docs/evidence/2026-11-21-dependency-maintenance.md).
Local maintenance is complete. Both exact environments, full gates and
changed-tool controls passed. Each locked audit covered 75 packages with zero
known vulnerabilities and zero skips. The maintainer subsequently authorized
publication. The [release receipt](docs/evidence/2026-11-21-0.11.5-release.md)
records both passing exact-source CI jobs and the verified tag.

The maintainer's `gzs-agent-context-diet` invocation also selects instruction
delivery cleanup for 0.11.5. Shorten the root and generated adopter instructions,
retain the binding requirements, and move conditional details to their owning
policies. Preserve the helper's managed-file contract and regenerate its resource
copy. See the [instruction delivery handoff](docs/handoffs/2026-11-18-discipline-evaluation-handoff.md#november-21-instruction-delivery-cleanup).

The [instruction delivery eval](docs/evidence/2026-11-21-instruction-delivery-evals.md)
adds project-owned evidence for the same patch. It restores the applicability
guard and records fixed comparative cases, deterministic grading and a
bounded native pilot. Broader reliability assessment remains open.

The Git assertion-order check now replays the saved native traces directly.
Keep this bounded evidence in the same patch and report the unaffected
manual observations separately.

The maintainer requested including released `gz-skills` **v0.14.0** in starter
0.11.5. Update the immutable component pin in the bundle, catalogs and
development bindings. The enabled catalog continues to expose the same skills.
The behavioral verification change belongs to the independently versioned
`gzs-agent-context-diet` 0.2.0 workflow. It adds no starter baseline or managed
file requirement. Retain the patch and verify the changed exact combination
under ADR-0001. Adopters select updates through their own reviewed migration.

## Current review — starter discipline evaluation, November 18, 2026

Completed bounded review of gz-starter and its use/extension of SP and gz-skills against the
maintainer's operating constraint of recurrent model drift. Preserve required
discipline; assess activation, precedence, sustained adherence and truthful
closeout before proposing changes. The
[current handoff](docs/handoffs/2026-11-18-discipline-evaluation-handoff.md)
records the discussion and proposed obligation/evidence audit followed by bounded
behavioral scenarios. The [November 19 evaluation](docs/evidence/2026-11-19-instruction-discipline-evaluation.md)
completes the first source/evidence audit and fresh native discovery checks,
including a separately requested duplicate-source repair. The authorized
[pilot](docs/evidence/2026-11-19-discipline-pilot-results.md) now covers three
cases in each host. The [completed assessment](docs/evidence/2026-11-19-discipline-evaluation-results.md)
adds the five remaining scenario families and fixed positive follow-ups. The
stack has not earned discipline acceptance: repeated locked-Python invocation
violations remain. The runner's trust/delivery, resume-scope and cache preflight errors
are diagnosed and corrected in disposable controls. Functional task results,
violations and setup diagnostics remain separate. The subsequent
[correction follow-up](docs/evidence/2026-11-19-discipline-corrections.md)
completes the sampled adopter link and declared-verification gaps with three
fresh corrective sessions. The maintainer accepted withdrawal of
[ADR-0004 edition 1](docs/superpowers/specs/ADR-0004-001-python-command-control.md):
the proposed enforcement subsystem exceeds the starter's lightweight scope.
The Python invocation requirement and observed failures remain; automatic
enforcement is not selected work. Continue from the evaluation findings through
existing policy, upstream workflows and native capabilities. The maintainer
subsequently selected bounded instruction cleanup: consolidate repeated maintenance
guidance, bind verification scope to SP's fresh-command discipline and separate
current handoff authority from history. This compatible correction is part of
released 0.11.4 below. No new tooling subsystem or broader comparative campaign is
selected. The November 19 maintenance below was published as
0.11.3; the current published starter is 0.11.5. The separately approval-gated
bootstrap correction/proposed 0.12.0 below remains open.

## Selected 0.11.4 scope — Codex duplicate-source repair, November 19, 2026

Published baseline **0.11.3**, immutable source
`309c1a204174d802c69fc7e3c4d65ec236abe121` -> released **0.11.4 / patch**.
Governing work: the maintainer's request to fix duplicate Superpowers discovery
found during the continued instruction evaluation. Restore the existing
project-owned activation and inherited-duplicate suppression commitment. The
existing approved native binding and ADR-0001 apply; no new ADR or PRD is needed.
The maintainer's November 20 clarification also requires explicit composition:
starter outer loop, SP inner loop, gz-skills supplemental. Reconcile repository
guidance, the adopter instruction source and its packaged copy under the
[ownership model](docs/architecture.md#outer-loop-inner-loop-and-supplemental-disciplines).
This clarifies existing responsibilities and adds no workflow or public interface;
retain the pending patch target and existing version mirrors.
The maintainer then requested the concrete cleanup identified by the review.
Preserve the prominent maintenance contract in each instruction entry point;
use the existing baseline, Python policy and adopted-stack procedure as the
authoritative detail. Align verification wording with SP and make the current
handoff resume point unambiguous. This is a compatible clarification of existing
requirements and source ownership, not a new workflow or supported interface.

Included: preview/review/apply the project-only `localize --host codex` repair,
preserve selected pins and user defaults, verify fresh discovery from root/src
with an outside cwd control, reconcile metadata/lock/resource mirrors and record
the research/audit and subsequent bounded pilot results. Current official advice informs the evaluation; it
does not change engineering requirements. Completed: the override, idempotent
preview, 15 duplicate pairs removed in fresh native discovery and unchanged user/
other-host settings. The original activation repair passed the full applicable
local gate: all four routine
checks, **95 unittest tests**, catalog/resource/version validation,
source-independent build and isolated installed verification. The November 20
ownership clarification passes 50 affected adoption/native-host tests, resource/
catalog/link checks, a fresh source-independent build and isolated installed
verification. These are dated results for those inputs. The subsequent cleanup
passed a fresh four-hook gate, resource/catalog/reference checks,
source-independent build and isolated installed verification. Root instructions
are 15.6% smaller by bytes and the adopter fragment 8.0% smaller, with requirements
retained through explicit pointers to existing authorities. Included local work
remaining at cleanup closeout: **none**. Model adherence remains unqualified.
The release continuation below records subsequent exact-source hosted CI.
The evaluation retains historical and untested behavior separately from the
actual native discovery evidence. Compatibility: local activation correction;
no component, public interface or adopter policy change.

Excluded: upstream changes, extra hooks,
global activation/uninstallation, comparative behavioral campaign, companion/adopter changes,
and native plugin installation. The subsequent maintainer request “git sync and release 0.11.4”
authorizes ordinary synchronization and publication after the release gates.
Release preparation migrates fresh Ruff 0.17.6/platformdirs 4.14.8 releases in both
Python baselines and setup-uv 10.4.0 in both CI jobs. The
[release receipt](docs/evidence/2026-11-20-0.11.4-release.md) records actual candidate
freshness, compatibility, security, verification and publication state.
**Published and verified November 20:** [0.11.4](https://github.com/tvproductions/gz-starter/releases/tag/v0.11.4)
at immutable source `75f0d83d1b7f4b073d31b06c85cdb20c6ef0cd63`. Both exact-source
CI jobs, annotated remote tag and downloaded tagged-source identity pass.
Included release work remaining: **none**. Conditional engineering limits and the
evaluation's negative discipline result remain; publication does not qualify model adherence.
The proposed bootstrap 0.12.0 remains separately
approval-gated. The [evaluation](docs/evidence/2026-11-19-instruction-discipline-evaluation.md)
owns observed results and the distinction between discovery and model behavior.

## Selected 0.11.3 scope — dependency maintenance, November 19, 2026

Published baseline **0.11.2**, immutable source
`1175433c950d47d5330e4a9a36a986f1a0c6ae26` -> released **0.11.3 / patch**.
**Published and verified November 19:** [0.11.3](https://github.com/tvproductions/gz-starter/releases/tag/v0.11.3)
at immutable source `309c1a204174d802c69fc7e3c4d65ec236abe121`. Both exact-source
CI jobs, annotated remote tag and downloaded tagged-source identity pass.
Included release work remaining: **none**; all excluded work remains open.
The subsequent maintainer request **“release 0.11.3”** authorizes release-specific
preparation, ordinary main commit/push, exact-source CI, immutable annotated tag
and GitHub publication. The
[release receipt](docs/evidence/2026-11-19-0.11.3-release.md) records those gates
and their actual outcome separately from the completed maintenance below.
Governing work: the maintainer's explicit `gzs-update-dependencies` invocation
from clean main `6535e9cd93baca66a21deb8243188db79796508a`. Restore the existing
latest-stable tooling commitment after new upstream releases; add no new product
requirement, policy, supported interface or architectural choice. The proposed
0.12.0 correction remains independently approval-gated, not a selected maintenance
target. Reuse ADR-0001's unchanged component-binding decision.

Included: inventory both Python baselines and all registry dependencies, runtimes,
uv/backend, root-managed example, Actions, components, catalogs and native source
bindings; migrate ty 0.0.105 -> 0.0.107, Import Linter 2.16 -> 2.17 and virtualenv
21.15.8 -> 21.15.9; reconcile locks, version mirrors and packaged bundle.
Acceptance: current official-source evidence, stable repeat resolution, exact
environment sync, empty outdated results, complete locked security audits, the
full repository gate and affected tool positive/negative controls on managed
Python 3.14.10 and independent 3.12.16. Record outcomes and remaining work in the
[candidate receipt](docs/evidence/2026-11-19-dependency-maintenance.md).

Completed locally: both migrations, stable repeat locks, exact environment sync,
empty outdated results, all four routine hooks (**95 unittest tests**) and
**29 checker CLI tests**, complete
75-package security audits per baseline with zero vulnerabilities/skips, catalog/
resource/version checks, source-independent build, isolated installed behavior/
typing and changed-tool positive/negative controls on both exact interpreters.
The [candidate receipt](docs/evidence/2026-11-19-dependency-maintenance.md) and its
machine-readable companion retain inputs, results and bounded platform claims.
Included local maintenance work remaining: **none**. Both exact-candidate hosted
CI jobs passed; current release-specific evidence and conditional acceptance are
recorded in the receipt above. Excluded:
bootstrap implementation/approvals, discipline experiments, unrelated backlog,
policy changes, native installation/activation and companion/adopter writes.
Git sync and publication were excluded from maintenance and are now separately
authorized by the release request. Retain cognitive DEFERRED / measurement UNKNOWN, ceiling
15, adopter-owned cohesion and embedded/platform/native qualification limits.
Compatibility impact: development-tool pin refresh; preserve application behavior,
Python families, routine hooks and project/user activation scope. Release
acceptance/publication requires the current candidate evidence and exact-source
verification recorded above.

## Selected correction — pre-implementation verification, November 17, 2026

The maintainer selected correction of the v0.9.0 adopter bootstrap deadlock:
authoritative pre-runtime verification, a supported executable hook/CI path,
automatic real-test requirements when implementation/tooling appears, concrete
existing-adopter migration and actual Windows/macOS evidence without Node.
Preserve genuine discovery/coverage failures and separate runtime-design approval.

Diagnosis reproduced: managed Python 3.14.10 exits 5 for empty discovery in an
invented documentation/configuration-only checkout. The runbook permits this
stage, but the worked hook runs discovery unconditionally. The
[design edition 3](docs/superpowers/specs/2026-11-21-bootstrap-verification-design-edition-3.md)
and [ADR-0003 edition 1](docs/decisions/ADR-0003-001-own-bootstrap-verification-in-the-starter.md)
received separate approvals on November 21. The design delivers an installed
verification development extra, automatic authored-asset transition, owned
test discovery and shell-only macOS/Windows workflow. Preserve producer tests,
adopter artifact validation and existing adopter behavior/coverage gates.

Release scope **0.11.6 → 0.12.0 / minor** for the new command, development
dependency and adoption interface. The [release receipt](docs/evidence/2026-11-21-0.11.6-release.md)
identifies `v0.11.6` at `6a44715f5fc40048c9767497a313a279dfc3a12a`.
The version agrees in both metadata owners, the root lock, the CLI,
packaged bundle and changelog. GitHub published
[0.12.0](https://github.com/tvproductions/gz-starter/releases/tag/v0.12.0)
from `7303deff043231d8bcbb789e52efdbdde6b7e2f0` on November 21.
Included release work remaining is **none**. See the
[0.12.0 release evidence](docs/evidence/2026-11-21-0.12.0-release.md)
for exact-source verification and the release-time `virtualenv` patch.

Completed work includes consumer diagnosis, design and ADR approvals, the
[audited implementation plan](docs/superpowers/plans/2026-11-21-bootstrap-verification.md#plan-audit),
local verifier and migration implementation, and installed macOS controls.
Exact-candidate producer CI and the private macOS and Windows workflow passed
their acceptance cases, including the required negative controls. See the
[candidate acceptance receipt](docs/evidence/2026-11-21-0.12.0-candidate-acceptance.md).
Conditional acceptance retains the standing cognitive deferral. Compatibility
scope is single-project CPython 3.14 development tooling; keep workspace and
embedded checks with their existing owners. Preserve the cognitive and native
limits. Adopter runtime work, native activation and unrelated backlog remain
outside this release. See the [handoff](docs/handoffs/2026-11-17-bootstrap-verification-handoff.md#resume-point-and-authority).

## Selected 0.11.2 scope — post-release dependency maintenance, November 17, 2026

**Published November 18:** [0.11.2](https://github.com/tvproductions/gz-starter/releases/tag/v0.11.2)
at immutable source `1175433c950d47d5330e4a9a36a986f1a0c6ae26`.
Both exact-source CI jobs, remote annotated tag and downloaded tagged-source
contents are verified in the release receipt below. Included release work
remaining: **none**. The draft correction and all other deferred work stay open.

**Publication authorized November 18:** the maintainer requested “publish 0.11.2”.
This selects ordinary main synchronization, immutable annotated tag and GitHub
release after the required exact-candidate gates. The
[release receipt](docs/evidence/2026-11-18-0.11.2-release.md) records final
acceptance and publication separately. No bootstrap-verifier implementation,
design/ADR approval, native installation or companion/adopter write is selected.

November 18 authorized maintenance follow-through: include the newly released
transitive fixes filelock 4.2.12, platformdirs 4.14.7, python-discovery 1.9.6 and
virtualenv 21.15.8 in both locks under this same compatible patch. The
[new candidate receipt](docs/evidence/2026-11-18-dependency-maintenance.md) records
fresh official inventory, exact environments, security audits and changed-package
controls. Direct tool/backend/runtime/component/Action selections remain current
and unchanged. Native Codex 0.170.0 now reports the selected component revisions;
that observation supersedes the earlier installed-version drift for this host,
without proving all-host discovery or Backplane readiness. No native mutation
was performed. Retain the draft correction's separate approvals/proposed minor,
conditional engineering limits and separate publication authority.

Published baseline: **0.11.1**, immutable source
`041c1989406c1b9c4978042661c2dd38ff1db160`. Released target: **0.11.2 / patch**.
Governing work: the maintainer's explicit `gzs-update-dependencies` invocation
after the clean post-release sync at `0667b3347bfc98cd26179fdc41f820ce67d2a2d2`.
Restore the existing latest-stable tooling commitment after new same-day releases;
introduce no new capability, adoption obligation or architectural choice.

Included: live inventory of both Python baselines, all registry dependencies,
uv/backend, example build backend, Actions, components and native source bindings;
migrate uv/uv_build 0.13.8 -> 0.13.9 and ty 0.0.104 -> 0.0.105; reconcile locks,
CI/reference guidance, version mirrors and packaged bundle. Acceptance requires
stable repeat resolution, exact-environment sync, empty outdated results,
security audits, the full repository gate and affected ty/backend controls.
Record actual results and remaining gates in the
[maintenance receipt](docs/evidence/2026-11-17-post-release-maintenance.md).

Completed locally: all three tool selections, both locked environments,
byte-stable repeat resolution, empty outdated results, 75-package security
audits per baseline with zero known vulnerabilities/skips, all four routine
hooks, catalog/resource/version checks, source-independent build and clean
installed CLI/example typing/preservation checks. Included source/environment
work remaining: **none**. November 18 native inventory matches selected sources;
broader discovery/readiness remains unverified. Exact-candidate hosted CI and
publication verification now pass; no included release gate remains.

Compatibility: execution-pin refresh only; preserve public behavior and uv's
>=0.13.5 caller minimum. No runtime-family migration or new ADR is needed.
Excluded/deferred: native installation/activation, companion/adopter changes,
the broader draft naming-rule patch and all existing roadmap work. Cognitive
DEFERRED / measurement UNKNOWN and native/embedded limits remain explicit.
Maintenance alone did not authorize publication; the later explicit request above
now supplies release authority. Historical receipts retain their original scope.

## Selected 0.11.1 scope — roadmap reconciliation, November 17, 2026

**Published November 17:** [0.11.1](https://github.com/tvproductions/gz-starter/releases/tag/v0.11.1),
source `041c1989406c1b9c4978042661c2dd38ff1db160`. Both exact-source CI jobs,
annotated remote tag and downloaded tagged-source contents are verified in the
[release receipt](docs/evidence/2026-11-17-0.11.1-release.md). The subsequent
maintenance target is recorded above; this section preserves the released scope.

Previous published baseline: **0.11.0**, immutable tag source
`ccac3b5e1ac03f2cf5642d7766aed6e68001997c`. Released target: **0.11.1 / patch**.
Governing correction: the maintainer requested reconciliation of obsolete
rename/ADR backlog entries after their verified publication. Correct the active
roadmap and continuation pointers without changing the released adoption contract.

Included work: distinguish completed 0.10.0/0.11.0 delivery from remaining
enforcement, real-adopter and platform work; link exact release/qualification
evidence; reconcile changelog and version mirrors. Acceptance requires reviewed
diff/references, consistent version mirrors, catalog/resource checks and the
applicable packaging checks. Record observed results in the current handoff.
No new feature, policy requirement or architectural choice is selected.

Completed locally: reconciliation and version mirrors; reviewed references and
diff; all four routine hooks, catalog/resource/lock checks, source-independent
build and isolated installed-artifact verification. Included implementation work
remaining: **none**. The maintainer subsequently requested “commit, push,
publish”. Candidate-specific freshness/security evidence is refreshed; unchanged
source analysis is retained in the [release receipt](docs/evidence/2026-11-17-0.11.1-release.md).
Ordinary sync, exact-commit CI and immutable tag/release verification completed.

Deferred/excluded: all implementation in the next-work sections, companion or
adopter edits and native activation. Compatibility: prose correction only; no
adopter migration is required. Publication: **verified**;
no unresolved product decision. No next feature release scope is selected.

## Selected 0.11.0 scope — application foundations, November 16, 2026

**Published November 17:** [0.11.0](https://github.com/tvproductions/gz-starter/releases/tag/v0.11.0),
source ccac3b5e1ac03f2cf5642d7766aed6e68001997c. Exact-source CI passed both
jobs; the annotated remote tag and downloaded source are verified in the release
receipt. The baseline/target accounting below describes this completed increment.

Published baseline: **0.10.0**, immutable release source
`6b236d87f301f689edae6934dabee9495df726d4`. Released target: **0.11.0 / minor**,
governed by the maintainer's foundations/house-style design request and
[approved design edition 3](docs/superpowers/specs/2026-11-16-application-foundations-design.md).
Outcome: coherent Python application guidance in both lanes, separate runtime
settings.json, environment/secrets handling, right-sized hexagonal guidance,
operator warnings/overrides and bounded worked verification.

Completed: repository gap review, exact-source GZKit drydock/house-style/hexagonal
comparison, comparison with selected gz-skills criteria, settings.json and
operator-authority decisions, approved design edition 3 and ADR-0002 edition 2.
Every adopter must identify its deployment/configuration contract; the selected
file location follows project, user, service, host or explicit portable scope.
Edition 1's builder review is complete; its two questions are resolved: keep the broader
Ruff/ty patch deferred, and retain the maintainer-reaffirmed rejection of all
paths containing spaces, including user-selected paths.
Edition 2's focused location/selection builder check found nothing important left.
Edition 3 incorporates Astral's application/library model, packaging and workspace
guidance, distinguishing these from interface and deployment/configuration scope.
A Python web service is an application and normally service/container scope;
portable operation requires a separately explicit relocation contract.
Design edition 3 was approved in the main conversation; the exact draft bytes
and approval context are preserved in the
[continuation handoff](docs/handoffs/2026-11-16-application-foundations-design-handoff.md).
The [implementation plan](docs/superpowers/plans/2026-11-16-application-foundations.md)
is revised with root-owned fixture verification/distribution integration,
pre-read rejection guards and concrete fixture schema/interfaces/commands.
November 17 [dependency maintenance](docs/evidence/2026-11-17-starter-maintenance.md)
updated both baselines; candidate-specific freshness and compatibility evidence
is recorded in the release acceptance receipt below.
The maintainer separately approved ADR-0002 edition 2 on November 17; its exact
reviewed draft and approval context are preserved with that decision. The revised
plan is implemented. Guidance/instructions/resources, starter path rejection
and the worked CLI/library fixture are delivered with **95 owning tests**,
the full gate and clean installed-artifact checks passing. Independent review's
four Important findings were corrected with reached-fault/negative controls;
see the [implementation evidence](docs/evidence/2026-11-17-application-foundations.md).
November 17: the maintainer explicitly requested Git synchronization and release.
Release-specific freshness, deeper analyses, installed typing and the bounded
release-delta review are complete; see the
[0.11.0 acceptance receipt](docs/evidence/2026-11-17-0.11.0-release.md).
Completed: synchronized source, exact-commit CI and verified annotated tag/
GitHub release. No included implementation or publication gate remains.
Cognitive measurement remains
deferred/UNKNOWN under the standing policy.

Compatibility: new guidance/default configuration responsibilities require
adopter review; preserve existing settings, interfaces, mandatory engineering
requirements and project choices. No automatic adopter refactoring. Excluded:
GZKit lifecycle/kernel, universal runtime library, upstream edits/releases,
native activation, real-adopter migration, management sidecars and full TUI/web/
desktop qualification. Publication completed under the November 17 request
after the documented source/CI gates. The receipt records version-mirror checks
for that immutable release.

## Completed 0.10.0 scope — ADR practice and canonical rename

Reconciled November 15, 2026 for the finite 0.10.0 release, governed by
[#12](https://github.com/tvproductions/gz-starter/issues/12) and approved design
[#13](https://github.com/tvproductions/gz-starter/issues/13). Published baseline
0.9.0 -> 0.10.0 / minor; version mirrors agree. Completed scope includes mandatory
ADR binding and link/local policy access, independently released companion ADR
contributions, targeted both-lane disabled-path qualification, genuine publisher
use/alignment, canonical naming and selected policy/tool maintenance. See the
[release acceptance](docs/evidence/2026-11-15-0.10.0-release.md) and
[combination receipt](docs/evidence/2026-11-15-adr-combination.md).

Compatibility: new mandatory pre-1.0 adoption requirements need reviewed adopter
reconciliation; existing authorities, profiles and Backplane-disabled settings
are preserved. Real-adopter migration/pilot, naming enforcement, management
sidecars, deterministic upgrades, broader platform proof and acceptance automation
remain deferred. Cognitive measurement is UNKNOWN under the standing deferral;
no full strict conformance is claimed. Publication is verified by the immutable
release tag and GitHub record. Historical planning/approval narratives remain
in their dated handoffs; they do not reopen completed release gates.

## Delivered baseline

- Immutable bundle, two native marketplace catalogs, independent template
  versioning and exact-SHA adopter provenance. Current selections are SP 7.0.2
  and gz-skills 0.13.0; Backplane 0.3.0 stays pinned and disabled. `bundle.json` owns
  those selections; exact pins do not establish upstream freshness.
- Preview/apply/status configuration, preservation/conflict/symlink/duplicate/gzkit
  checks, unittest coverage and read-only structural backport assessment.
- Python-only lite/full adoption policy, expanded Astral acceptance, explicit
  lane selection, adopter SemVer and new-major PRD rules. These are binding
  review requirements; the helper does not certify conformance.
- One starter-owned `update-gz-template` skill, introduced in 0.6, with canonical
  packaged bytes and protection for adopter edits. Generic engineering and
  maintenance skills remain upstream-owned.
- **0.8.0:** `configure --host codex|claude|opencode`, project-only `localize`
  activation repair, and `run-opencode` for OpenCode 2.2.0's inherited duplicate-ID
  failure. Scope repair preserves adoption records; it is not a version migration.
- macOS CLI/native runtime scope proofs for Codex 0.166.0, Claude Code 2.1.316
  and OpenCode 2.2.0, including inside/outside controls and preserved user
  settings. Claude project installation and OpenCode v2 support are delivered;
  combined-stack Backplane acceptance remains separate and deferred.
- **0.9.0 Windows correction:** normalize discovery identifiers and scope-test
  paths. Public-helper regressions cover all three hosts using Windows path
  semantics; this does not prove fresh-session native discovery on Windows.

See the [0.9.0 release receipt](docs/evidence/2026-11-08-0.9.0-release.md),
[three-host receipt](docs/evidence/2026-10-31-three-host-repo-scope.md),
[changelog](CHANGELOG.md) and [current handoff](docs/handoffs/2026-11-18-discipline-evaluation-handoff.md).
Historical receipts establish their stated inputs and scope, not current
universal acceptance.

### Canonical rename selected: gz-starter

**Completed and published in 0.10.0.** The November 14 decision was executed:
canonical repository/local folder, distribution and CLI are **gz-starter**;
the display name is **GZ Starter**. Desktop primary-folder binding, relocated
environment/hooks, installed command/alias behavior and release-source CI are
recorded in the [release handoff](docs/handoffs/2026-11-15-adr-release-session-handoff.md)
and [release receipt](docs/evidence/2026-11-15-0.10.0-release.md).
The legacy CLI alias, Python import, marketplace identity, record directory and
update-skill ID remain intentional compatibility interfaces; see the
[migration guide](docs/rename-gz-starter.md).

Remaining work is downstream propagation under each adopter's authorization:
inventory its source/version/SHA and local changes, preview reconciliation,
preserve immutable provenance and verify preservation, rollback and discovery.
Include this in the real-adopter pilot below; do not repeat the starter rename
or assume publication migrated existing adopters.

### Mandatory ADR practice across the trio

**Completed and published in 0.10.0.** Governing issues
[#12](https://github.com/tvproductions/gz-starter/issues/12) and
[#13](https://github.com/tvproductions/gz-starter/issues/13) are closed completed.
The approved specification/plan and separately approved ADR-0001 edition 1 led
to mandatory both-lane policy, link/local policy access, preservation/conflict
behavior, independently released gz-skills procedure/template and Backplane
checkpoint integration. Genuine use/alignment in all three publishers and the
source-bound behavioral controls are recorded in the
[exact-combination receipt](docs/evidence/2026-11-15-adr-combination.md).

This completes the bounded trio delivery, not universal adopter/native-host
acceptance or Backplane enablement. Each adopter must reconcile its authorities
and verify actual installed/discovered sources. Reuse applicable approved ADRs;
obtain separate explicit approval of an identified new/replacement edition before
dependent implementation. Do not request completed design/ADR approvals again.

## Next work, in recommended order

The [lite management records](#lite-management-records-and-follow-through) are
active design work. The other items below retain their own recorded status.

### ty 1.0 enforcement

Published baseline **0.16.0** at `887d5363f44fbb33043138f9a5c347e6b5829705`.
The first enforcement increment adds requirements for both Python adopter
lanes and qualifies as minor work. The maintainer approved **0.17.0** for
this increment on December 2, 2026. The strict-hexagonal follow-up retains
its separate scope and approval conditions.

The first increment covers blocking warnings, strict equality, explicit cast
and branch diagnostics, rule-specific suppressions and the full locked hook
scope. The rollout also enables `unsound-return`, strict generic narrowing,
missing generic arguments and return inference across the configured scope.
Existing adopters reconcile their own root settings and verify their hook and
CI. Release acceptance requires consistent version mirrors, the four
routine hooks, bundle and installed-artifact checks, and standalone X-Plane
positive and negative controls. The embedded simulator and adopter rollouts
require their own evidence.

The [implementation plan](docs/superpowers/plans/2026-12-02-ty-enforcement.md)
records the diagnostics and acceptance steps for each increment.

### House naming and layout — deferred enforcement

**Guidance and starter path rejection shipped in 0.11.0.** All 15 topics in the
[house policy](docs/engineering/naming-and-layout.md) were reconciled with the
approved foundations design. The helper rejects supplied/resolved spaced paths
before target content access or changes; the CLI/library reference and installed
preservation controls are delivered. See the
[implementation evidence](docs/evidence/2026-11-17-application-foundations.md).

Remaining: the broader November 14 Ruff/ty activation proposal, majority-rule
quota and 14-finding remediation, plus separately reviewed adopter enforcement
and migration. The [original proposal evidence](docs/evidence/2026-11-14-naming-layout-proposal.md)
is historical input, not evidence that these remaining changes are active.
Select a bounded scope before implementation, reuse existing design/ADR approvals
where applicable and obtain approval only for actual new/replacement decisions.
Keep all four routine checks and prove affected declaration/artifact behavior.

### Complete an authorized real-adopter pilot

FDAU remains the primary candidate, subject to authorization in that repository.
Exercise adoption and a subsequent template upgrade against real project edits.
Preserve domain code, existing authorities, explicit lane, settings and native
activation scope. Record reviewed source and target versions/SHAs.

Completion requires observed configuration, applicable Python/Astral acceptance,
fresh native discovery, preservation and rollback evidence. Report unresolved
requirements explicitly; successful configuration is insufficient. Feed concrete
pilot findings into the reporting and upgrade proposals below.

### Provide reviewed template upgrade and rollback tooling

The [canonical update workflow](docs/updating.md) exists; deterministic three-way
reconciliation remains proposed. `localize` repairs activation but does not
upgrade adoption provenance or merge changed managed files.

Completion requires original/local/target previews, explicit conflict handling,
coherent reconciliation of managed records/guidance/host settings/update skill,
preserved adopter edits and plugin enablement, and tested rollback. Exercise
public helper seams with invented fixtures and a separately authorized pilot.
Do not install plugins or overwrite user defaults as a migration shortcut.

### Close remaining native/platform proof gaps

The harness support priority is **Codex → Claude Code → OpenCode v2 →
Google Antigravity CLI (`agy`) → Muse Code (`muse`)**. Antigravity is the
first candidate for an additional harness. Both new harness proposals remain
unscheduled and retain their own acceptance requirements.

Keep completed CLI/runtime scope proofs separate from these open checks:

- Codex desktop picker and model-visible invocation in a fresh project session.
- Windows repository skill-link materialization and fresh native discovery;
  `core.symlinks=false` produced placeholders in the November 1 checkout.
- Other host operating systems and model invocation paths not covered by the
  macOS CLI receipts.

Completion requires exact host/version/source identities, actual invocation or
discovery results, inside/outside controls and preserved user settings for each
claimed target. The [October 18 Windows Codex CLI receipt](docs/evidence/2026-10-18-codex-discovery-verified.md)
proves its published 0.4.0 fixture, not universal current-host readiness.
The 0.10.0 ADR combination receipt adds its exact Windows Codex observations;
it does not close the broader normal-profile/other-host gaps.
Test the actual embedded XPPython3 host separately; standalone 3.12 tool probes
do not establish simulator/plugin compatibility.

### Qualify Google Antigravity CLI workspace compatibility

Proposed, unscheduled. Qualify an opt-in `agy` workspace with the adopter's
existing `AGENTS.md` and an explicit `.agents/skills.json` pointing to exact-SHA
Superpowers and gz-skills checkouts. Require isolated root, nested, outside and
mixed-Codex evidence before describing the pilot as verified. First-class host
support is a separate backlog stage gated on repository-owned native activation
and duplicate-source behavior. [Antigravity plan](docs/superpowers/plans/2026-12-09-agy-harness.md)

### Qualify Muse Code workspace compatibility

Proposed, unscheduled. Qualify `AGENTS.md`, Muse's trust behavior, and flat
project-skill discovery in an isolated Muse Code CLI profile. First-class host
support is a separate backlog stage gated on proven project-scope installation
or a separately approved scoped launcher with equivalent behavior.
[Muse plan](docs/superpowers/plans/2026-12-09-muse-harness.md)

Both items use the published **0.20.0** baseline. An opt-in workspace contract
would be additive minor work, with **0.21.0** as the candidate only if selected
for the next release. Each host can qualify independently. The shared design
and proposed ADR establish the scope for review. Backplane remains deferred.
[Harness design](docs/superpowers/specs/2026-12-09-agy-and-muse-harness-design.md) ·
[Proposed ADR-0012 edition 1](docs/superpowers/specs/ADR-0012-001-provision-additional-harnesses-at-repository-scope.md)

### Make adoption acceptance independently inspectable

The [strict-adoption design](docs/engineering/strict-adoption-design.md)
proposes automatic lane, evidence and PRD validation. The
[publisher PRD guard](#selected-0212-scope--publisher-major-release-prd-guard)
implements the PRD reference check.
Design reporting that distinguishes declared lane, managed configuration,
Python conformance, native discovery and release eligibility. Preserve the
upstream profile schema and existing planning/lifecycle authorities.

Completion requires public-helper positive and negative controls for missing,
failed, stale and inapplicable evidence, explicit exceptions with owner/revisit,
and absence of a lane. Do not infer acceptance from configuration, a profile
string or an installed plugin. Validate major-release PRD requirements without
implementing a competing requirements-tracking system.

The maintainer selected this as the final planned feature before a proper 1.0.0,
after ADR practice, pilot feedback, upgrade/rollback work and platform evidence.
Include applicable architectural-decision approval and alignment evidence;
field presence cannot establish human approval. Existing mandatory adoption
checks remain in force before reporting automation exists. Prepare a newly
written 1.0.0 PRD and finite release scope; this feature alone does not establish
1.0.0 readiness or authorize publication.

#### Design-stage adopter acceptance case

Exercise the read-only adopter report before the team opens implementation
planning. Use an invented design-stage project for automated tests. Give it a
draft design, a design-question map, and an existing adopter lock. Report the
required, present, missing, and inapplicable records for that stage in the
project's existing authority.

- For the first `0.1.0`, locate the selected release scope and verify that it
  names a release outcome, resolves requirement IDs, records exclusions, and
  gives measurable acceptance criteria. Use the design and question map as
  inputs to that record. For a major, including `1.0.0`, also
  check for a newly written PRD that governs that major.
- Show the status of the project's design approval and distinguish applicable
  approved ADRs from new or materially changed decisions. For each applicable
  new decision, check the reference to the exact ADR edition and its separate
  approval evidence. Report which work depends on unresolved approval. The ADR
  approval deadline remains before dependent implementation.
- Run negative cases for a missing release scope, an unresolved requirement
  reference, and approval pointing to a different edition. Run a positive case
  with the required records and references resolved. Report the observed
  evidence and leave product scope, requirements and design judgment to the
  Operator.

### Lite management records and follow-through

The maintainer directed completion of the previously selected lite records,
storage split and associated workflow decisions. On December 3, 2026 the
maintainer approved [ADR-0005 edition 3](docs/decisions/ADR-0005-003-own-lite-management-records-in-the-starter.md).
The maintainer approved the reconciled design and authorized implementation
on `main` on December 3. Local implementation and host acceptance are
tracked in the [implementation plan](docs/superpowers/plans/2026-12-03-lite-records-adoption.md).
The first delivery is the [selected 0.19.0 minor](#selected-0190-scope--lite-management-records)
after published **0.18.2**.

| Deliverable | Decision and completion evidence | Current status |
| --- | --- | --- |
| Six lite records | Deliver `REQUIREMENTS.md`, `BACKLOG.md`, `ROADMAP.md`, `WORK.md`, `RELEASES.md` and `CHANGELOG.md`. Six JSON sidecars in `.gzlite/records/` own structured facts. Markdown owns narrative and presents generated views. Brownfield adoption requires exactly one JSON record per published changelog entry. Verify the installed greenfield path, brownfield reconciliation, repeat rendering and interrupted-write recovery. | [ADR-0005 edition 3](docs/decisions/ADR-0005-003-own-lite-management-records-in-the-starter.md) and the [feature design](docs/superpowers/specs/2026-11-22-lite-records-adoption-design.md) are approved. macOS and Windows installed records checks and the hosted Linux gate passed on the qualified inputs. [Qualification evidence](docs/superpowers/plans/2026-12-03-lite-records-adoption.md#implementation-checkpoint) · [0.19.0 scope](#selected-0190-scope--lite-management-records) |
| Typed commit records | Carry the selected small typed JSON record on each governed new commit. Verify the actual resulting Git commit and its references, including merge, squash, revert and copied-metadata failure cases. Keep the four routine checks. | Outstanding. Finish the encoding, prospective adoption boundary and enforcement design after the record contract is stable. |
| Lite-to-heavy transfer | Verify an explicit transfer into Backplane's native issue identities and relationships. Preserve criteria, history, evidence and unresolved work, then switch authority with verified arrival. Lite remains independently usable. | Outstanding. Complete the paired mapping and qualify its target with Backplane. |

Close each deliverable against released behavior and actual adopter evidence.
Carry unfinished obligations and their next gates in the current handoff.
Backplane retains ownership of its native lifecycle and independent releases.
Use the [design-stage adopter acceptance case](#design-stage-adopter-acceptance-case)
to check that lite records supply the required scope, requirement references
and approval references before implementation planning.

## Parallel maintenance: dependency scans and update candidates

The November 7 hosted scans and real update-PR generation passed after the
minimum-only uv correction; the historical failure and recovery evidence is in
the [completed receipt](docs/evidence/2026-11-07-dependabot-uv-compatibility.md#hosted-verification-completed--november-7).
The [0.11.1 release receipt](docs/evidence/2026-11-17-0.11.1-release.md) refreshes
candidate-specific freshness/security evidence and retains the same-day 0.11.0
maintenance/analysis, including both locks, Lizard 1.26.1 requalification and
actual uv 0.13.8. This does not claim
any update PR was merged or all future scan behavior is verified. Preserve the
two Python baselines, exact locks and adopter-owned schedules. Review remaining
PR applicability against the current locks; root build-only updater behavior and
real embedded-host proof remain separate gaps. Native/plugin qualification
retains the release receipt's explicit scope limits; do not reopen the completed
Lizard scoring-contract requalification as an unperformed check.

## Unscheduled upstream dependencies

### Cognitive engine integration

Tracked as [issue #1](https://github.com/tvproductions/gz-starter/issues/1),
without milestone or promised delivery date. The current starter-wide deferral
applies to this checkout and both adopter lanes: **DEFERRED / measurement UNKNOWN**,
ceiling 15, conditional acceptance without strict-conformance claims. Consumer
preparation provides 42 qualification
fixtures, independent source inventory, provenance and ceiling checks; no real
engine is installed or qualified.

On an authorized upstream candidate, qualify the selected CPython AST approach
at ceiling 15, including keyword conditionals and functions under module-level
loops/match. Preserve public contracts, fail-closed discovery, historical failing
evidence and upstream ownership. Complete the issue's corpus/qualification proof
before removing the exception. Leave gzkit untouched; create no extraction
project, private scorer or incidental plugin installation. See the
[integration boundary](docs/engineering/cognitive-integration.md) and
[extraction assessment](docs/evidence/2026-10-24-gzkit-cognitive-extraction.md).

### Backplane readiness

Keep SP-BP disabled until readiness and explicit adoption are established.
Require upstream host/adapter acceptance and reviewed combined-stack evidence
before claiming support. Existing Claude/OpenCode SP + gz-skills support does
not depend on that future acceptance. Backplane owns requirements tracking,
labels, backlog/release monitoring, handoffs and lite/heavy definitions; do not
duplicate those lifecycles here.

The current release receipt rechecked component selections and retained the
cognitive deferral and disabled Backplane. Historical revisit dates do not
establish availability or readiness; revisit at release preparation and candidate
delivery, with independent qualification before removing the cognitive deferral.
This reconciliation neither qualifies an engine nor enables Backplane.

## Python engineering policy follow-up

Delivered: `src/` packaging with uv_build, centralized configuration, locked
execution, reviewed Ruff selection, ty, unittest and pre-commit; expanded
[Astral acceptance](docs/engineering/astral-acceptance.md) and
[worked migrations](docs/engineering/astral-migrations.md). The approved four
routine hooks remain Ruff check/format, ty and unittest. Deeper analysis stays
outside routine hooks and routine CI.

The [0.11.0 receipt](docs/evidence/2026-11-17-0.11.0-release.md) records the latest
candidate's C901/Lizard, coverage, Interrogate, Vulture, Bandit, dependency audit,
deptry, Import Linter and installed-typing results with findings and scope limits.
Do not continue describing those completed checks as unperformed.
Cosmic Ray has bounded runtime/worker controls, not a production mutation score.
Shared/local analysis-utility ownership remains unresolved; cohesion selection
and verification remain adopter-owned.

Use the settled [lizard-functions-v1 contract](docs/engineering/ccc-contract.md)
at function/module/overall ceilings 20/20/20. Syntax/discovery failures fail
closed. Historical complexipy scores are defect-reproduction evidence only;
they do not establish cognitive acceptance. Preserve the
[earlier remediation record](docs/evidence/2026-10-18-complexity-remediation.md)
without presenting its cognitive result as current qualification.

Reusable Python-version idiom/stdlib review and generic dependency maintenance
belong to gz-skills. The selected Pythonic-pattern workflows are not a complete
version audit; record that coverage gap and review a released upstream workflow
before adding routing. Do not create a local maintenance skill or freshness
reporter. Refresh release-specific evidence for actual candidate inputs rather
than treating old measurements or exact pins as current acceptance.

## Later extensions requiring separate design

- Language/environment and CLI/TUI/web/desktop support matrices. Current template
  support remains Python-only; do not derive another language's policy from it.
- Adopter-selected new-project product templates, without a mandatory framework.
- Optional registration of project-owned operational plugins.

No roadmap entry authorizes implementation in an adopting or upstream repository,
plugin installation, GitHub mutation, tag movement or release publication.
