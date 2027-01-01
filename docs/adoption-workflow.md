# Adopt the skills stack

Choose the procedure that matches the project:

| Starting point | Procedure |
| --- | --- |
| New Python product | [Greenfield setup](../README.md#quick-start-an-existing-or-empty-project) |
| Working product with no starter adoption record | [Apply project configuration](#apply-project-configuration) |
| Existing adopter moving to a different starter revision | [Adopter migration and updates](migrating-from-gz-starter.md) |
| Existing setup with inherited plugin activation to repair | [Preview, apply, and verify `localize`](adoption.md#repository-owned-installation-and-brownfield-repair) |
| Existing project evaluating structure only | [Read-only backport assessment](backport.md) |

## Skills and executable tools

Skills route requests, apply project policy, and review evidence. The
`gzlite` CLI handles repeatable inspection, configuration, and verification.
Use `uv run --locked gzlite <command> --help` in the reviewed starter
checkout. Run `verify` from the adopter's locked environment.

| Tool | What it establishes |
| --- | --- |
| `backport --project <root>` | Top-level inventory for a migration review. |
| `configure --project <root> --host <host> --starter-ref <sha>` | Managed-file preview. `--apply` writes the reviewed configuration. |
| `migrate --project <root> --starter-ref <sha>` | Preview migration from a recognized legacy starter lock. |
| `freshen --project <root> --starter-ref <sha>` | Preview reconciliation of an existing GZ Lite adopter. |
| `status --project <root>` | Managed-file state against the matching starter release. |
| `localize --project <root> --host <host> --starter-ref <sha>` | Project activation repair preview. `--apply` writes local overrides. |
| `run-opencode --project <root> -- <args>` | A scoped OpenCode session or native discovery command. |
| `verify --project .` | Artifact and required unittest results for a supported adopter checkout. |
| `adoption check --project . --review docs/adoption.md` | [Reproduce the workflow decision](#verify-workflow-adoption) for first adoption or upgrade with the installed candidate. |
| `version` and `validate` | The checkout's declared template version and bundle/catalog consistency. Git and GitHub establish release identity. |

The starter owns one skill, `gzl-update`. Starting with 0.16.0, the `gzlite`
plugin delivers it on Claude and Codex. The scoped OpenCode launcher reads it
from the installed package. It guides release selection,
reviewed migration and reconciliation while using Git, `gh`, and the helper
for executable steps. Upstream `gzs-project-setup` uses its settings helper to
record the chosen profile. `gzs-quality-gate` runs project-defined checks, and
`gzs-update-dependencies` uses the owning package and plugin tools. The adopter
owns its migration mapping, exact ADR approvals, release scope, and acceptance decision.
Record managed configuration, fresh native discovery, product checks, and
acceptance evidence in the project's existing records.

## Shared requirements

Both lanes MUST identify deployment/configuration ownership and follow the
[configuration contract](project-configuration.md) and
[application foundations](engineering/application-foundations.md). Inventory
existing formats, environment names, paths, data and automation before a reviewed
migration; preserve working settings and project authorities. Require actual
consumer and installed-preservation evidence, recording unavailable host checks.

If the [entire project has no runtime settings](project-configuration.md#projects-without-runtime-settings),
review its declaration and confirm the settings result. Otherwise require
`settings.json` at bootstrap, declare and lock Pydantic Settings at the
configuring boundary and register the actual loader in `tool.gzlite.verify`
when implementation begins. Exercise the [typed settings contract](project-configuration.md#required-typed-settings-boundary)
before acceptance. In either case run `gzl runtime-settings verify --project .`
alongside the project suite or use the combined `gzl verify` gate.

For recurring updates and projects where the update skill is unavailable, use
the [canonical template update procedure](updating.md).

The [adoption runbook](adoption-0.5.md) defines explicit lane selection and
applicable adoption/release analysis for both lanes.

Adopt the [outer/inner-loop composition](architecture.md#outer-loop-inner-loop-and-supplemental-disciplines):
starter supplies the outer loop, SP the inner development loop, and gz-skills
supplemental engineering disciplines. Preserve project authority and carry this
model into the project's linked instructions. This document guides adoption;
upstream workflows retain their owners.
For ADRs, read the
[architectural-decision policy](engineering/architectural-decisions.md) and
[policy access/reconciliation guide](adoption.md#architectural-decision-policy-access).
Keep suitable existing decision collections and actual approval history. Select
an immutable source link, a repository-local policy copy, or both; preserve that
choice and its provenance. Helper configuration does not establish portable ADR
workflow discovery, behavioral qualification or adoption completion. Propagation
awaits reviewed released companion contributions and three-publisher evidence.

Read [the adoption guide](adoption.md) for native host loading,
compatibility checks, updates, and rollback.

For structural adoption in an existing project, read
[backport guidance](backport.md). Run the read-only assessment, map
existing sources to proposed targets, and implement only useful, authorized
changes with project verification. Configuration adoption does not move code.

Full Python baseline adoption requires the
[Astral alignment contract](engineering/astral-alignment.md). Inventory layout,
packaging, configuration and enforcement gaps, then implement necessary
refactoring within the authorized project scope. Preserve public behavior and
project authorities. Existing layout is not automatically exempt; compatibility
exceptions require evidence, an owner and revisit condition. Configuration-only
work reports the remaining migration explicitly.

Use the [Astral acceptance contract](engineering/astral-acceptance.md) to record
each requirement, actual evidence, applicability and owned exceptions in the
project's existing authority. Follow the [worked migrations](engineering/astral-migrations.md)
for application, typed-library and workspace paths. Reconcile effective uv/Ruff/ty
configuration, exact selected environments, executable provenance and clean
installed behavior before claiming full Python acceptance. File configuration
and fresh-session native discovery remain separate results.

Before choosing versions, use the adoption guide's “Getting current SP and
gz-skills” procedure. Check latest published releases, distinguish development
main from a release, and record reviewed full SHAs. The starter pins are a
baseline, not an instruction to keep SP behind because Backplane is deferred.
Allow `0.0.0` only as an unpublished bare-scaffold placeholder. As soon as any
original implementation, tests, documentation or configuration is added, set
the initial project version to **0.1.0**. Do not release project-owned work as
`0.0.0`. Correct unpublished `0.0.0` projects containing original work and align
runtime version output and release records. Verify this before accepting
adoption. Preserve existing published
versions and tags; follow the mandatory [versioning policy](versioning.md).
Also use its “Maintaining the adopted stack” procedure for the starter template,
SP, SP-BP and gz-skills at adoption and scoped maintenance. Compare recorded
provenance with upstream releases/commits, preserve app additions and overrides,
and record independent adopt/defer decisions. Track SP-BP updates without
enabling it while readiness and explicit adoption remain pending.
Generic maintenance routes to gz-skills `gzs-update-dependencies` for authorized
updates and `gzs-dependency-risk-audit` for risk assessments. Keep the starter's
role to policy and adoption bindings; do not add a competing local maintenance
skill. The pinned gz-skills maintenance skill also supports freshness-only
reviews and starter/plugin inventory without changing pins or environments.
For the starter and every adopter, apply the mandatory
[completed-migration binding](baseline-policy.md#dependency-maintenance-means-completed-migration):
a maintenance/update/upgrade/freshen request or bare `gzs-update-dependencies`
invocation completes migration to the most current stable versions, including
new families, and verification. Override older portable review-only defaults;
only explicit check/freshness/assessment/no-changes requests are read-only. Do not
stop at recommendations or an offer to apply. Preserve product requirements and
retain older versions only for demonstrated incompatibility with an owned, dated
exception. Preserve approved starter Python policy over upstream profile defaults;
choosing a profile remains explicit and separate from helper configuration, but is
required before adoption can be called complete.

Establish the exact target project and a reviewed published starter revision.
Read the starter's [versioning contract](versioning.md). Record its
declared template version and exact SHA independently of the app version;
confirm published release/tag identity separately. Legacy unversioned locks
require reviewed reconciliation, never an inferred label or silent rewrite.
Read the [project configuration contract](project-configuration.md);
inventory app dependencies, locks and settings, preserve additions and reviewed
overrides, and report freshness/adoption gaps. The helper leaves these files
untouched and does not resolve packages or load application settings.
Inspect project instructions, existing plugins and skill discovery, and gzkit
ownership. Keep app rules and existing user changes. Do not make a copy of an
upstream skill tree or install the same skill through two discovery contracts.

## Apply project configuration

Inspect existing lock records before configuring a project. Use the
[adopter bridge](migrating-from-gz-starter.md) for `.skills-first/` or
`.gz-starter/` state and `gzlite freshen` for an existing `.gzlite/` adoption.
Use `configure` for a project adopting GZ Lite for the first time.

From the separate, reviewed starter checkout, substitute the absolute project
path and the full release commit SHA you verified. Use `codex`, `claude`, or
`opencode` for the project's host.

```sh
project_root=/absolute/path/to/product
starter_ref=FULL_STARTER_SHA
starter_host=codex
uv run --locked gzlite configure --project "$project_root" --host "$starter_host" --starter-ref "$starter_ref"
```

Review the preview and the [ADR policy access options](adoption.md#architectural-decision-policy-access).
Supply the same `--adr-policy link` or `--adr-policy local` option on preview
and apply when selecting an explicit mode. After the preview is reviewed:

```sh
uv run --locked gzlite configure --project "$project_root" --host "$starter_host" --starter-ref "$starter_ref" --apply
uv run --locked gzlite status --project "$project_root"
```

A conflict requires reconciliation of the specific source or file; do not remove
other installations or use a force overwrite to make it pass. If the project
already owns `AGENTS.md`, preserve its rules and add a startup instruction in
the authorized project edits. Direct agents to read `AGENTS-gzlite.MD` and run
its [mandatory freshness check](engineering/verification-policy.md#session-start-freshness-is-a-check)
at the start of every work session. Verify the root instructions lead to the
fragment on the selected host before accepting adoption.
Profile choice is separate; do not infer lite/heavy from the components selected.

Native installation is a separate, explicit operation. Require repository/project
scope for installation, marketplace registration and enablement. Do not install
globally/at user scope or use unscoped commands that alter user defaults. Shared
native download caches do not imply user-wide activation. If the host cannot
preserve repository scope, record the limitation instead of falling back to a
global/user install. Follow only the guide for the active host and preserve
existing upstream versions. For a
configuration-only request, stop after configuration and identify installation
as pending. OpenCode v2 supports the active SP/gz-skills pair through its upstream
adapters; Backplane's OpenCode lifecycle remains deferred.

Existing adopters can also opt in to [Antigravity CLI workspace discovery](adoption.md#antigravity-cli-workspace)
in a separate pilot checkout. Stage the locked Superpowers and gz-skills
sources, then verify the paths Antigravity actually loads.

For [opt-in Muse Code workspace discovery](adoption.md#muse-code-workspace),
use the repository root as the workspace and verify the project-owned rules
and flat skills with per-run trust and an outside-workspace control.

For Claude Code, confirm installed project plugins and fresh-session discovery
after applying configuration. The [Claude Code procedure](adoption.md#claude-code)
applies to first adoption and upgrades.
Keep installation, version updates and enablement separate. An update request
does not authorize widening activation. Codex CLI 0.166.0 `plugin add` enables
the plugin user-wide even from a project-local marketplace; do not use it as
a project update or reinstall command. Record and verify revisions, project
enablement and unchanged user defaults independently.

SP-BP is an expected addition to the target stack and is disabled by default. Preserve existing backlog/handoff practice; do not
install or activate Backplane as part of ordinary adoption. Its future activation
requires an explicit readiness review and configuration change.

Verify actual SP and gz-skills discovery in a fresh session. If Backplane is later
explicitly adopted, also verify its compatibility contract. Record exact sources and PASS/FAIL/UNKNOWN; status/configuration is not
proof of loading. GitHub authentication, a real issue preflight, and any mutation
scenario require the corresponding authorized environment. Do not operate on
production issues just to test installation. Backplane's manifest version does
not prove a published release or cross-harness readiness.

## Prepare or repair the project roadmap

| Starting point | Roadmap action |
| --- | --- |
| New product | Adapt the [roadmap template](../templates/ROADMAP.md) from the reviewed starter. In a checkout created from GitHub's template, replace the copied GZ Lite milestones with the product's direction. Link selected work to the product's first-release scope. |
| First adoption into a working product | Inventory the existing roadmap or tracker view, release scope, and published history. Improve the existing roadmap with the project owners and create one from the template if no strategic roadmap exists. |
| Current adopter upgrading GZ Lite | Use the [reviewed template update](updating.md#canonical-sequence) to refresh the managed instructions. Inspect the project-owned records under the new guidance and reconcile any mixed entries as part of project review. |

The configuration and update commands deliver the managed instructions.
Project owners write or reconcile the roadmap and release records.

Find the product's [accepted next-major PRD](versioning.md#select-work-from-the-next-major-prd)
before choosing work in either lane. Check the requirement and the behavior
it protects on first adoption, upgrade and resume. Keep the project's own
priorities when replacing sample content. At publication,
[trace selected outcomes](versioning.md#trace-a-selected-outcome-to-publication)
to landed changes and results at the tag.

For a new product copied from the GitHub template, start a product-owned
changelog for its first publication. Keep the starter's release history
accessible through the recorded starter tag or provenance link. For an
existing product, verify release identity before moving inherited starter
history to its provenance record and preserve the product's published entries.

For an existing project in either lane, use the
[artifact reconciliation procedure](versioning.md#reconcile-an-existing-project)
with the project's current record owners. In the existing adoption or work
record, link the revised roadmap, the destination of relocated work, and any
release-history evidence or unresolved gaps. Review the result by following
one selected milestone to its governing scope and acceptance, and one claimed
shipment to its published release. If the project has yet to publish, use its
first-release scope as the control and keep draft history with that scope.

If the project uses generated lite records, apply the procedure below. Keep
the existing workflow for other projects, including heavy projects with
Backplane deferred.

## Verify workflow adoption

On first adoption and every upgrade, run this read-only check from a clean
checkout before recording acceptance. Keep the existing owners in control
until the maintainer accepts the reviewed transfer. A Heavy selection stays
incomplete while Backplane awaits qualification and explicit activation.
Preserve its tracker, settings and continuation. Record the qualification gap.

For Lite, reconcile the [twelve managed paths](#adopt-the-lite-management-records)
and commit them with the selected profile and supporting local evidence.
Inventory original trackers, local decisions, release archives, approvals and
open work with their owners. In the existing adoption record, document how to
restore the originals and how you tested recovery. Keep disputed facts open
and record each correction with its owner. Use the project’s existing issue
or adoption history to retain earlier decisions.

Include one fenced section in the tracked adoption record. Replace the
example IDs and paths with the project’s real sources. Each inventory row
identifies a tracked source or preserved export, its accountable owner and
the proposed disposition (retain, archive or transfer). Account for the
complete set with the current owners before approving any transfer.

```gzlite-adoption
{
  "inventory": [
    {"source": "docs/scope.md", "owner": "editor", "disposition": "retain"},
    {"source": "docs/archive/tracker.md", "owner": "planning team", "disposition": "transfer"}
  ],
  "requirement": "R-READ",
  "criterion": "C-READ",
  "outcome": "W-READ",
  "release": "V-FIRST",
  "decision": null
}
```

The requirement authority must pin a separate UTF-8 PRD. Put the exact
criterion ID before its statement, for example `C-READ Read a draft`.
Copy the statement into its criterion in the requirements source. Pin
the PRD edition approval, plan, work approval and observed evidence.
Select one live continuation with a next action. Include the outcome in a
roadmap milestone and its selected or published release. For an unpublished
scope, supply the approved gate evaluation and keep draft changes unassigned.
For a current published release, fetch the exact `v<version>` tag, pin the
publication tag to its resolved commit and link each entry to release members
and their landed Git revisions. Imported publication history follows the
archive checks below. Review whether the behavior survived any reverts.

```bash
uv run --locked gzlite adoption check --project . --review docs/adoption.md
```

- **Incomplete (1)** flags a gap. Follow the diagnostic, correct the owning
  source, review the regenerated views and repeat from the corrected commit.
- **Ready for review (2)** leaves acceptance pending. Follow the reported
  criterion in the pinned next-major PRD and read its exact edition approval.
  Verify that the selected work delivers the stated result. Resume it from
  WORK.md and compare the observed behavior, gates and version rationale
  with the approved members. For a first release, verify its finite scope.
  For a publication, check the actual tagged behavior, release channels and
  user-facing entries. Merged work can remain outside release scope. Confirm
  all owners, open work, historical wording and recovery evidence, including
  any source that the inventory might have missed.
- **Accepted (0)** identifies the reviewed commit and the verified maintainer
  decision. Complete the other applicable project and host checks before
  declaring the whole adoption complete.

The built-in approval reader supports a project that already trusts SSH-signed
Git decisions. A maintainer who confirms the inventory and reviewed evidence
replaces only the null decision in the next commit and signs that commit using
the project’s established process. Use the full reviewed parent SHA and the
maintainer principal recognized by that process.

```json
{
  "status": "accepted",
  "revision": "0123456789abcdef0123456789abcdef01234567",
  "inventory_confirmed": true,
  "maintainer": "editor"
}
```

Repeat the check at the decision commit with `--allowed-signers` pointing
to an independently maintained Git SSH allowed signers file outside the
checkout. Use the project’s trusted maintainers only. An unsigned or
unverifiable identity leaves a complete trace ready for review. Projects
using other approval systems keep their original approvals and record the
verification gap. A new revision needs fresh review. For imported history
supply the same `--governing-ref` as the tracked records check when needed.


## Adopt the lite management records

Use the installed `gzlite records` command after explicitly selecting lite.
The six root Markdown files and their six JSON sidecars under
`.gzlite/records/` are project-owned. Edit the sidecars for structured facts
and the Markdown outside the generated regions for narrative.
[Ownership and recovery decision](decisions/ADR-0005-003-own-lite-management-records-in-the-starter.md)

Use `ROADMAP.md` to plan future milestones and record remaining deferrals.
The generated view uses published release membership to omit shipped outcomes.
Use `CHANGELOG.md` for verified changes in published releases. The generator
omits entries without a published release association. Keep planned changes in
the roadmap or issue tracker. After upgrading an existing lite checkout, review
`gzlite records render --project .`, apply the reviewed update with `--apply`,
and verify the result with `gzlite records check --project .`. Review any
adopter-authored text outside the generated regions through its existing owner.
[Artifact boundaries](versioning.md#roadmap-and-changelog) ·
[Generated-view decision](decisions/ADR-0017-001-limit-lite-views-to-their-release-boundaries.md)

Use `WORK.md` for the active continuation in this layout. See
[handoff and resume](engineering/verification-policy.md#handoff-and-resume) for
the prompts that all adopters use, including projects with a different
continuation owner.

For a new project, preview the twelve paths, inspect the report and apply
the exact digest printed by preview.

```bash
uv run --locked gzlite records init --project . --namespace my-project --plan ../records-plan.json
uv run --locked gzlite records init --project . --apply ../records-plan.json --expect-sha256 <digest>
```

For an existing project, supply all six seed files and a reviewed transfer
inventory through `--seed` and `--transfer`. When migrating a changelog, also
use `--inspect-dir` with a new directory outside the live checkout. Verify
every published entry appears once under its original release, retains its
wording and has an archive-backed source reference. Keep an immutable,
byte-exact copy of the old changelog retrievable using the project's normal
access. Reconcile legacy unreleased entries against the roadmap or issue
tracker and retain their provenance during transfer. The live changelog
governs until verified apply finalizes. Refresh
the archive, transfer map and plan if someone edits a governing source while
the candidate is under review. Use the project's normal review to retire
other transferred authorities and record their dispositions.
[Transfer file and schema](superpowers/specs/2026-11-22-lite-records-adoption-design.md#preview-and-apply-contract)

For each imported publication, pin the changelog as it appeared at release
in `history.publication`. Pin the full archived section in `history.source`,
from the unique level-two version heading to the next level-one or level-two
heading or end of file. Keep Unreleased outside that section. The reader
recognizes `## 0.1.0`, `## v0.1.0` and bracketed versions with an optional
space-separated date. It compares the section with the pinned publication.
For Git commit evidence, fetch the full `v<version>` tag and pin its peeled
commit. A local tag also triggers comparison with its own `CHANGELOG.md`.
If the date is part of the heading, include the heading in the first archived
entry and omit that range from replaced headings. Inspect the draft's open
work link and its unassigned source record before applying the transfer.

Commit the twelve files together and run `gzlite records check --project .
--require-tracked` in a clean checkout using the locked environment. For
historical releases the check uses the repository's declared `origin/HEAD`
or an exact governing branch or remote-tracking ref supplied through
`--governing-ref`, such as `refs/heads/main`. Make the cutover ancestry and
archive available in that checkout and record the verified commit in the
existing adoption record. A passing local check establishes the file and
source checks. Review any remaining authority dispositions before recording
adoption acceptance.

After sidecar edits, preview with `gzlite records render --project .` and
apply with `--apply`. If a transaction is interrupted, run
`gzlite records recover --project .`, review the reported action and
apply recovery with `--apply --expect-sha256 <digest>`. Resolve reported
conflicts before continuing. Keep local plans and inspection copies private
and discard them after verification.

### Select the live lite continuation

During reviewed initialization or reconciliation, choose the existing record
that owns the next action. Record the opt-in in the project's existing
handoff instructions. Add one selector outside the generated region in
`WORK.md`. For an existing prose section, enclose its body with markers
using the same lowercase ID. Keep the heading and unrelated notes in place.

```markdown
<!-- gzlite: continuation prose next-step -->

## Next step

<!-- gzlite: continuation-begin next-step -->
Review the reading list against the approved plan.
<!-- gzlite: continuation-end next-step -->
```

For structured execution, use `<!-- gzlite: continuation execution E-READ -->`
to select the existing `E-READ` entry in `.gzlite/records/work.json`. The
entry owns its continuation. The CLI stores the narrative and observed Git
state in its existing continuation field and updates the generated view in
the same transaction. Review any authority conflict before selecting a target.

Use the installed CLI from the checkout root. Inspect with `resume` and
use the returned target and revision when saving the next action or blocker
and links to existing evidence in a UTF-8 message file.

```bash
gzlite records resume --project .
gzlite records handoff --project . --expect-target "$target" --expect-revision "$revision" --message-file "$message_file"
```

Use the handoff result's target and revision as evidence of the save. A fresh
`resume` reports that identity, revision and narrative. If a save reports a
stale revision, inspect again and reconcile the intervening change. A missing
or ambiguous selection requires reconciliation before continuing. Recover a
pending transaction with the existing reviewed `records recover` procedure.
Recheck affected facts when `git_drift` is true and verify authorizations at
their source before acting. For a conversational `resume` request, take the
next authorized action after the readback. A named checkpoint applies to
that invocation.
After the local operation returns a verified save, the conversational
`handoff` and `handoff + git sync` requests continue through the project's Git
sync procedure. `handoff only` ends after readback.
[Handoff and resume](engineering/verification-policy.md#handoff-and-resume)

Both commands use the checkout's private records lock. A protected Git
directory can block access in an agent session. Use the host's approved
permission for the `gzlite-records` directory under the worktree's Git
administration directory, or run the installed command from the project
terminal. Codex's default workspace-write profile protects `.git`.
[Codex protected paths](https://learn.chatgpt.com/docs/agent-approvals-security#protected-paths-in-writable-roots)

[Continuation decision](decisions/ADR-0013-002-verify-the-live-lite-continuation.md)

## Configure the adopter verifier

Apply this procedure in both lanes for a single-project CPython 3.14 checkout
using gzlite 0.15.0 or later. For 0.14.x, keep the `gz-starter verify` hook
and the corresponding workflow and settings until you update GZ Lite.
Keep workspaces and XPPython3 on their existing project-owned verification
paths. Treat native discovery, runtime-design approval, configuration and
product acceptance as separate results.

For a greenfield checkout, require project metadata, the managed exact Python
pin, a valid lock, a README when declared, and the
[supported unittest hook](engineering/verification-policy.md#bootstrap-and-implementation-verification-for-adopters).
Use a uv non-package project during preparatory work. If build metadata is
already present, set `[tool.uv] package = false` until the package is buildable.
The first source, tooling or test asset activates behavioral verification
regardless of this setting. Reconcile package metadata and its lock as soon as
the product is ready for installation and perform the installed-product checks.

From the adopter root, record the current unittest, coverage, and CI commands.
An established project using the standard direct unittest hook can first
exercise [standalone verification](engineering/verification-policy.md#bootstrap-and-implementation-verification-for-adopters)
with its existing hook and project-owned CI. Keep any separately owned suites
in the verifier's `additional_suites` settings so their tests are accounted for.
Resolve the reviewed verifier release tag to its full commit SHA with Git. Add
the extra as a dev dependency using that exact SHA:

```sh
uv add --dev "gzlite[verification] @ git+https://github.com/tvproductions/gzlite.git@FULL_RELEASE_SHA"
uv sync --locked
```

Set up the [supported unittest hook](engineering/verification-policy.md#bootstrap-and-implementation-verification-for-adopters)
before running the gate. Reuse the existing unittest hook category and
configure discovery through `[tool.gzlite.verify]` if the project uses a
supported non-default layout. Preserve the other three routine checks and
existing coverage. For 0.28.1 and later, migrate the focused hook and canonical
workflow together. Exercise the focused hook on representative changed files
and complete the full acceptance suite with the direct verifier:

```sh
uv run --locked gzlite verify --project .
```

Use the lock generated by uv. Record the verifier tool's immutable pin and the
adopted template's version and source separately. When CI is in scope, copy
the recipe that matches the project's supported runners to
`.github/workflows/verify-python.yml`. Set the exact Python pin, select a supported
uv version and record the corresponding official archive digests.

- [macOS ARM64 and Windows x64](../src/gzlite/resources/templates/verification/verify-python.yml)
  is the default and is supported by earlier verifier releases.
- [macOS ARM64 and Linux x64](../src/gzlite/resources/templates/verification/verify-python-posix.yml)
  is supported by GZ Lite 0.18.0 and later.

The recipes use uv 0.14.0 to provision CPython 3.14.11 from its built-in
catalog. For earlier uv releases that lack the matching download, use the
[pinned Astral download metadata](project-configuration.md#provision-managed-cpython-31411).

Both recipes authenticate before fetching private source and verify the exact
event SHA. Preserve the selected job IDs and executable steps. Keep required
product-specific setup, checks and coverage cadence in project-owned workflows.
During a staged migration, a project-owned workflow under its own filename can
run the current locked gate on pushes and pull requests while the canonical
recipe is pending. Record the actual job results for the event SHA either way.
The `freshen` finding checks for the canonical file and hosted results require
separate evidence.

### Migrate existing adopters from 0.9.0 or later

1. Record current starter, verifier and app versions and exact sources, lane,
   pending paths, and existing hook, CI and coverage commands. Review current
   vs. target changes and identify the rollback commit and tracked configuration
   to restore. Preview `migrate` or `freshen` using the
   [adopter guide](migrating-from-gz-starter.md).
2. Apply the reviewed dev-pin and uv lock change. Replace only the old
   unconditional unittest hook with the supported entry. Retain other hooks,
   product dependencies, coverage scope/thresholds, managed Python pin and
   native settings. Verify any existing discovery layout before switching.
3. Reconcile CI, `AGENTS.md`, the generated fragment, requirements and handoffs
   together. Supersede old bootstrap instructions. Preserve earlier failed
   receipts, runtime-design approval requirements, prior skip history and
   every outstanding acceptance gap.
4. Run the direct verifier and full pre-commit gate. Review the diff, exact
   command results and the installed outcome. Use ordinary sync separately
   when authorized. If rollback is needed, restore the reviewed old hook, CI,
   instructions, tool pin and corresponding lock together and rerun its owning
   checks. Preserve existing product changes and current adoption records.

Ordinary `configure` previews or applies managed adoption configuration. Edit
the adopter's existing hook, CI, pyproject or handoff only in the reviewed
migration. A bootstrap result records verified preparatory artifacts and product
test N/A. Complete the remaining adopter checks before claiming acceptance.
