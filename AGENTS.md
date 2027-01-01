# GZ Lite

Use `gzlite` or its synonym `gzl`.
Existing adopters start at [the migration guide](docs/migrating-from-gz-starter.md).

Before editing, read `README.md` and `docs/architecture.md` and check live
repository state. For adoption, follow `docs/adoption-workflow.md` and
preserve the target project's instructions.

At session start, compare the selected release scope with the latest published
release and its tag. If a release is pending, notify the maintainer in the
first update after the check with the target version and any known blocker.
Use the [version decision procedure](docs/versioning.md#required-version-decision-procedure).

Accept **GZ Lite**, **GZ Starter**, **starter** and **starter template** for `gzlite`.
Resolve an adopted template by its recorded source, version and exact SHA.
Use canonical repository, package, command and skill identifiers in provenance
and executable instructions.

Before the startup freshness check, compare Codex skill sources with the
selected binding even when older skills load. Follow
[native discovery recovery](docs/structure.md#native-development-skills)
for missing skills. In converted checkouts run
`gzlite codex-activation --project ROOT` from a trusted independent install.
Report drift and defer work requiring the new selection until verified.
Keep [status and recovery](docs/adoption.md#checkout-local-codex-activation)
available. This publisher still tracks its binding. Do not convert it.

**Dependency maintenance MUST complete migration to the latest stable versions
of every in-scope dependency and tool, including new families.** A bare
`gzs-update-dependencies` invocation is update mode. Review-only requires an
explicit check, assessment or no-changes request. Apply the Python-family,
product-contract and evidenced-exception rules to this starter and both adopter
lanes. Start every work session with one bounded freshness check of project
dependencies and tools, GZ Lite, Superpowers, gz-skills and Superpowers Backplane
against official sources. Flag drift and stale or unavailable evidence in the
first progress update after the check. Migrate in separately authorized
maintenance. Read the [completed-migration binding](docs/baseline-policy.md#dependency-maintenance-means-completed-migration)
and [session-start procedure](docs/engineering/verification-policy.md#session-start-freshness-is-a-check).

## Work and verify

Use the native skills selected in `.codex/config.toml`. **Starter is the outer
loop, SP is the inner loop, and gz-skills is supplemental.** Starter frames
objective, scope, requirements and completion. Apply the owning SP development
workflow within that context and use gz-skills for distinct engineering needs.
Keep SP's workflow intact. Follow the [workflow routing](docs/architecture.md#choose-the-workflow-that-owns-the-request)
and [native discovery checks](docs/structure.md#native-development-skills).
Verify actual discovery and report unverified host and Backplane limits.

In a GZ Lite publisher checkout, use the repo-local
[gzl-tier-parity skill](.agents/skills/gzl-tier-parity/SKILL.md) when planning,
changing or releasing a shared adopter, CLI, state or release contract. Check
the Go counterpart and record applicability in the owning work record.

Adopter instructions are mandatory. Write them with explicit actions, evidence
and completion conditions. Preserve project authorities and settings, report
unmet requirements and evidenced exceptions, and keep failing checks visible.
Use invented fixtures for the public scaffold. Only Python is supported in
lite and heavy. For new product-target guidance, identify the applicable
language/environment, product type and verification. Extend language support
only through its own baseline.

Use direct `git` and `gh` commands for repository and GitHub operations.
Reserve Python for substantive processing and invoke it with
`uv run --locked python` on the exact managed pin and supported uv. Work and
commit on `main` unless the maintainer requests a feature branch. Preserve
unrelated work and normal hooks. Editing grants no authority to install plugins,
mutate GitHub issues, tag or publish.

Follow SP verification-before-completion and the
[verification policy](docs/engineering/verification-policy.md). Before planning
commits, [check what the hooks and final gate run](docs/engineering/verification-policy.md#control-test-cost-and-repetition).
Use focused checks for coherent changes, including
[bounded dependency updates](docs/engineering/verification-policy.md#verify-dependency-and-tool-updates),
and reuse matching results across hooks, CI and closeout. Routine commits use
focused tests; exact-commit CI owns routine integration. Use the full local
gate once on the settled candidate when required evidence is unavailable from
CI or a release gate must pass before a push. Add public
regression tests for meaningful defects.
[Record evidence once](docs/engineering/verification-policy.md#record-decisions-and-evidence-once).
Keep Astral settings in the root `pyproject.toml`, including workspaces.

- When a full local gate is needed, run the
  [starter checkout gates](docs/engineering/verification-policy.md#starter-checkout-gates).
- For analyzer changes, run the [checker CLI suite](docs/engineering/verification-policy.md#starter-checkout-gates)
  explicitly.
- For bundle changes, validate the pins and both catalogs. After changing a
  source mirrored into the wheel, regenerate with
  `uv run --locked python tools/package_resources.py` and check the mirrors.
  See the [resource and catalog checks](docs/engineering/verification-policy.md#starter-checkout-gates).

## How testing works

The maintainer locked this on 2026-12-29, in the same words for GZKit, GZ Lite
and GZ Go Lite. Only the maintainer changes it. Where another instruction,
skill, handoff or tool in this repository asks for more, this table wins.

| When | What runs | How long |
|---|---|---|
| While working | The one test for what you are changing. That is all TDD asks for | Seconds |
| On a push | Lint, plus tests for the code that changed | A minute or two |
| On a schedule | The full suite; failures become a to-do list | Nobody waits |
| Before a release | The full suite, and it must pass | Once |

- Lint means the Astral tools: Ruff (check and format) and ty.
- Fix it, check it quickly, fix it again. A wording change needs no test.
- Never run the full suite for a commit or a push. A CI run may start on a push,
  but never wait for it.
- A check is owed again only when something it depends on changes.
- If a tool demands more than this, stop and tell the maintainer.

## Decisions and release scope

Before selecting work and on resume, follow the
[next-major PRD review](docs/versioning.md#select-work-from-the-next-major-prd).
Recheck the accepted revision and live roadmap against any earlier handoff.
Preserve deferred work and require evidence of the outcome behind each ID.

Follow the [ADR policy](docs/engineering/architectural-decisions.md) and reuse
approved `docs/decisions/` entries. Write an ADR only for an architecture
decision that meets the gz-skills rule. Record everything else in its own home.
Obtain separate explicit approval of the exact edition before work that depends
on it. Continue other authorized work.
Keep approval evidence and edition history with the ADR. Use the selected gz-skills
procedure/template under the [exact-source qualification](docs/evidence/2026-11-15-adr-combination.md).

At requirements intake, planning and closeout, execute the
[required version decision procedure](docs/versioning.md#required-version-decision-procedure).
Use the existing release-scope authority for the published baseline, proposed
target, governing work, completed/remaining/deferred scope, compatibility and
acceptance evidence. PRDs guide majors, including a newly written PRD for
1.0.0 and every other major. Selected work and requirements drive minors.
Compatible fixes drive patches. Dependency, tool, lockfile and publisher pin
refreshes alone stay unreleased. Before assigning or reusing a patch, even
when the maintainer names it, identify the existing commitment, the defect
or clarification and the check that verifies the correction. Apply this
check before editing release files or publishing. Reuse a valid pending
target and require a finite first release. Missing required PRD, scope or
version evidence blocks the applicable claim. Report baseline → target,
governing work and verified mirrors.

Keep `ROADMAP.md` for future milestones and deferrals. Archive or remove a
milestone from it when it ships. Record implementation and verification in
their owning work or release records. Add only verified, committed changes to
`CHANGELOG.md` as part of publication, grouped under the applicable Keep a
Changelog categories. Keep planned work in `ROADMAP.md` or the issue tracker.
Follow [artifact boundaries](docs/versioning.md#roadmap-and-changelog).

`bundle.json` owns the starter's `template_version`. `pyproject.toml` and
both starter plugin manifests mirror it. Record version and exact SHA in
new adopter provenance. Keep
template, adopter and component versions independent. Adopters may use
`0.0.0` only for an unpublished bare scaffold. Set `0.1.0` when original
implementation, tests, documentation or configuration is added. Preserve
published versions and immutable tags. For release preparation, read the
[release procedure](docs/versioning.md#preparing-and-publishing-a-release).
For companion policy or release work, run the
[ecosystem consistency check](docs/versioning.md#ecosystem-policy-authority-and-consistency).
This starter is the alignment source for gz-skills and SP-BP. Keep their
workflows tool-agnostic and their release ownership independent.

## Native changes and ownership

Keep installation, version updates and activation separate and project-owned.
Preserve user defaults and installed copies, and suppress inherited duplicates
locally. Use explicit project-scoped operations. Report unsupported repository
scope and leave activation pending. Shared caches grant no activation authority.
For adoption, localize repairs and native updates, follow
[repository-owned installation and brownfield repair](docs/adoption.md#repository-owned-installation-and-brownfield-repair)
and [updates and rollback](docs/adoption.md#updates-and-rollback). Preview,
review and apply `localize` for brownfield activation repair. Verify installed
revisions and enablement separately. Codex 0.166.0 `plugin add` enables
user-wide. Do not use it for project installation, updates or reinstalls.
For OpenCode 2.2.0 project commands, use the
[scoped launcher](docs/adoption.md#opencode)
`uv run --locked gzlite run-opencode --project <root> -- <args>`.

Read [ownership](docs/structure.md) before changing catalogs, adoption tooling
or skills. The starter owns the catalog, helper, marketplace adapters, guidance
and the plugin for its narrow `gzl-update` skill. Use its
[update contract](docs/updating.md) for adopters. This checkout publishes the
template and never adopts it. Keep generic workflows and skills upstream,
and operational skills and domain code project-owned. FDAU is a design precedent.
Keep Backplane deferred until ready and explicitly adopted. It owns lite/heavy
and its workflow lifecycles. Preserve existing project authorities and avoid a
competing ledger or gzkit lifecycle.

## Python baseline and tooling

Bind operator inputs with Pydantic Settings at the owning Python boundary.
Load the required `settings.json`, declare and lock the dependency, and prove
validation before effects under [ADR-0020](docs/decisions/ADR-0020-001-require-typed-python-settings.md)
and the [settings contract](docs/project-configuration.md#required-typed-settings-boundary).
Use `gzl runtime-settings schema` and `gzl runtime-settings check` to inspect and
validate the publisher's runtime inputs. Run `gzl runtime-settings verify --project .`
to check the project's real loader under [ADR-0021](docs/decisions/ADR-0021-001-enforce-python-settings-conformance.md).
Resolve release identity from recorded
metadata, tagged sources and publication evidence.

For Python work, read [Python engineering](docs/engineering/python.md). This
starter and non-gzkit adopters must meet
[Astral alignment](docs/engineering/astral-alignment.md). Use `src/`, uv_build
for pure Python, central metadata and tool settings, locked uv and installed
artifact verification. At adoption or affected reconciliation, complete
[Astral acceptance](docs/engineering/astral-acceptance.md) using the worked
migrations. Reconcile nonconforming adopter layout/settings while preserving
behavior, data and authorities. Record evidence, owner and revisit condition
for exceptions. Keep configuration, Python acceptance and native discovery
separate.

Use only Astral `python-build-standalone` CPython for project-selected runtimes.
Use uv-managed Python N-1 (currently 3.14.x) and standalone 3.12.x for
XPPython3. Check exact supported patches against official releases, pin
`.python-version` and CI, and inspect the host-owned embedded runtime separately.
Follow the [distribution policy](docs/baseline-policy.md#python-distribution)
and [family and patch selection](docs/baseline-policy.md#allowed-python-families).
Use a minimum-only uv requirement, checked in `pyproject.toml`, and record
actual provenance. Allow supported callers independently of CI's selected
version. See [uv executable compatibility](docs/baseline-policy.md#uv-executable-compatibility).
For design or dependency review, assess Python 3.14 opportunities with the
[versioned docs and adoption criteria](docs/engineering/python.md#version-aware-design)
and record concrete benefits, risks and decisions.

Keep the four routine hooks limited to locked Ruff check, Ruff format, ty and
unittest. Pin `unittest-parallel` in the development lock and use it for full
suites. Never use pytest. Keep C901 (ceiling 20) and deeper tooling outside
routine hooks and CI. For adoption, release acceptance or on-demand analysis, follow
[the deeper-tool requirements](docs/engineering/python.md#adoptionrelease-analysis-and-on-demand-hygiene)
and the [complexity contract](docs/engineering/ccc-contract.md) when measuring
C/C/C. Report required missing, failing or stale evidence explicitly. Keep
the cognitive ceiling at 15. Report the [publisher's failed measurement](docs/evidence/2026-12-14-gz-mindload-qualification.md)
and compare affected work with that baseline. For the starter and both adopter
lanes, use **DEFERRED / measurement UNKNOWN** only where qualification and
measurement remain unavailable under the [starter-wide deferral](docs/engineering/cognitive-integration.md#starter-wide-qualification-deferral).
Acceptance remains conditional. Missing delivery alone does not block progress.
Adopters own cohesion pins and verification. For mutation work,
inspect structured worker/test outcomes
under [the Python policy](docs/engineering/python.md#complexity-policy-ruff-complexipy-and-lizard).

## Handoff and resume

Use `gz-skills:gzs-router` and `gz-skills:gzs-session-handoff` for these prompts.

- `handoff` or `handoff + git sync` requests a fresh handoff and authorizes Git
  sync. Write and read back the handoff, then explicitly invoke
  `gz-skills:gzs-git-sync` in the same turn. `handoff only` ends after readback.
- `resume` or `resume <path>` requests execution. Read the active or named
  handoff and its governing sources, recheck live state and act on the next
  authorized step. Continue until the selected work is complete or a
  concrete blocker requires input.

Follow the [handoff and resume procedure](docs/engineering/verification-policy.md#handoff-and-resume)
directly when skill discovery is unavailable.

## Git synchronization ritual

On an authorized sync, follow the
[starter Git synchronization procedure](docs/engineering/verification-policy.md#starter-git-synchronization)
even when skill discovery is unavailable. Fetch and review scope before
staging. Keep normal hooks, push ordinarily and verify
remote SHA alignment and completed CI for that exact SHA. Report sync,
release acceptance and publication separately.

## Starter tooling maintenance

Before release preparation, scoped tool upgrades or quarterly maintenance, read
the [starter inventory and receipt procedure](docs/engineering/python.md#periodic-dependency-freshness-review).
Use `gzs-update-dependencies` for maintenance and `gzs-dependency-risk-audit`
for risk review. If unavailable, follow the owning procedure and report the gap.
Check official stable releases across tool families, and retain evidenced
exceptions with an owner and dated revisit. The
[baseline policy](docs/baseline-policy.md) owns adopter ranges. Distinguish
policy changes from checkout pin refreshes in release notes and adopter reviews.
