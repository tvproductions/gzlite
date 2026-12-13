# Risk-based verification

Maintainer direction, November 14, 2026. Applies to the starter and Python adopters
in both lanes. Keep strong engineering evidence while limiting work to changed
behavior and its plausible consumers. Verification effort must not grow with
unrelated repository history.

## Select scope, not ceremony

| Change | Required local evidence |
| --- | --- |
| Human documentation or comments only | Review the diff and references; no new behavioral tests |
| Bounded CSS, markup, labels or layout | Changed-file checks where applicable, relevant existing tests and invented rendered review at affected widths/formats |
| Owning behavior | Owning seam tests; affected caller/compatibility checks when contracts change |
| Shared interface or rule | Affected owners/consumers; full gate when impact is broad or uncertain |
| Persistence, recovery, security or consequential decisions | A reached-fault regression and evidence for affected effects/consumers; full gate when shared state or uncertain impact warrants it |
| Verification machinery, workspace/tool configuration, interpreter or dependency selection | Full applicable gate once for the coherent candidate |
| PR/main integration and release/migration acceptance | Full applicable gate and evidence for the actual deliverable |

The diff's semantics decide scope. A mixed module named `reporting.py` may also
contain rules or persistence; the filename alone cannot justify a narrow run.
Project-owned hooks must distinguish documentation, affected owners, explicit
focused selections and broad-risk changes. Unknown ownership broadens checks;
invalid selections, empty discovery and failures must not become green results.
Use existing scope options and native changed-file support. Do not build a new
framework or permanent evidence registry just to select a few tests.

Keep Ruff check, Ruff format, ty and unittest as routine check categories. Local
hooks may check changed files and focused modules; CI runs the full gate at
deliberate integration checkpoints, not necessarily every feature-branch push.
Keep tools, configuration, assertions and exit-status rules consistent between
scopes. Full checks remain directly runnable. Dependencies, imports, resources,
packaging and entry-point changes require corresponding build/installed proof;
ordinary presentation edits do not require rebuilding an unchanged workspace.

Follow SP's applicable development workflow and its verification-before-completion
discipline. This policy supplies the project-specific check scope: execute each
selected command completely, with fresh output and its real exit status, before
claiming the result. The full selected command need not be every repository check.
Small reversible work can update an applicable existing plan briefly. Select
independent review, negative controls and build/installed proof for the changed
boundary and its consequences; retain stronger evidence where the owning workflow
requires it. Preserve separate approval for actual new architectural choices;
routine details within approved decisions do not need another ADR.

## Bootstrap and implementation verification for adopters

For an ordinary single-project CPython 3.14 adopter, use the installed
`gzlite verify` command through the existing unittest hook category. The
[bootstrap adoption procedure](../adoption-workflow.md#configure-the-adopter-verifier)
owns the immutable development pin and migration. Keep the separate Ruff
check/format and ty hooks. In `.pre-commit-config.yaml`, use this local hook:

```yaml
- repo: local
  hooks:
    - id: unittest
      name: unittest and bootstrap verification
      entry: uv run --locked gzlite verify --project .
      language: system
      pass_filenames: false
      always_run: true
      stages: [pre-commit]
```

Run `uv run --locked gzlite verify --project .` to inspect the direct
result and `uv run --locked pre-commit run --all-files` to exercise the gate.
Exit `0` establishes either verified bootstrap artifacts with product tests
explicitly N/A or a required suite with at least one successful adopter test.
Exit `1` reports invalid artifacts, unsupported inputs or a failed required
suite. Exit `2` identifies invalid CLI arguments. Review the printed trigger
paths, discovery omissions and original unittest diagnostics.

A docs/config-only checkout must still have valid metadata, an exact Python
pin, an up-to-date lock, centralized tool settings and an eligible unittest hook. Any authored source,
executable tooling or test asset makes the adopter suite applicable. This
includes ignored and untracked files. Keep the hook unchanged across the
transition. Review assertions for relevance and preserve coverage commands,
source scope, thresholds and cadence. Source- and test-bearing links, unknown
reparse points and ambiguous or unreadable inputs block verification.

Use `[tool.gzlite.verify]` in the root pyproject for an existing valid
unittest layout. Defaults are `start = "tests"`, `pattern = "test*.py"` and
unittest's implicit top level. `top_level = "."` selects a project root when
the test directory is an importable package. Keep paths inside the checkout.
Discovered local test modules must account for the inventoried candidates.
A package `load_tests` aggregator may return cases from its own inventoried
children. Check owning gates before migrating a more dynamic layout.

For hosted CI, use one of the [supported shell-only recipes](../adoption-workflow.md#configure-the-adopter-verifier)
at `.github/workflows/verify-python.yml`. Match the selected Python pin and
review the uv version and platform archive digests. The macOS/Windows and
macOS/Linux recipes authenticate before fetching and check the exact event
commit. Each runs the direct verifier and the full pre-commit gate. The direct
call checks hook eligibility independently because pre-commit can exit successfully when a
hook is absent or disabled. Preserve additional existing checks in CI and
observe the required jobs for the actual event SHA. CI is optional during
local bootstrap. An actual workflow run supplies the hosted result.

Keep workspace test/coverage aggregation and the XPPython3 reference or host
checks with their original owners. The starter itself always runs its existing
producer suite and installed-distribution checks. A producer pass qualifies the
tool. Each adopter still verifies its exact checkout and separately records
adoption, native readiness and product acceptance.

## Control test cost and repetition

Before adding a test, name the plausible defect and observable consequence it
catches. Reuse or strengthen an existing owning oracle before adding another
workflow fixture. Do not freeze incidental wording/private structure, mirror an
implementation helper, or duplicate canonical behavior through every wrapper.
Consequential behavior corrections need failure at a stable seam; reversible
wording/style edits can use focused checks and invented visual review.

Reserve complete workflow/render/backup tests for claims needing those effects.
Ordinary policy cases should not regenerate every format or repeat persistence
and recovery. Justify expensive tests by the risk cheaper evidence misses.
Consolidate/remove tests only with evidence that their useful oracle survives;
a broad test-quality audit is separate work, not a prelude to every edit.

Run hosted negative controls inside a qualification job that captures and
asserts the exact subprocess exit and intended diagnostic. A job passes when
all outcomes match their expectations and fails for a mismatch or execution
problem. Keep the real adopter verifier and routine hooks unchanged. Use one
manual fixture qualification workflow for this matrix. Preserve historical CI
results and keep deliberate failure states out of independent workflow runs.

Run the full gate once for a coherent integration candidate. When commit hooks
provide that gate, use them as the final run rather than first repeating it by
hand. Earlier results may support unchanged areas when their inputs and scope
remain applicable; cite their date and exact inputs as historical evidence.
They do not establish a fresh execution or a current completion claim. Run the
selected checks freshly for the current change and claim; repeat other checks
when their relevant inputs or risk change. Documentation-only closeout uses
fresh diff/reference checks and may cite earlier code-test evidence by date.
Never describe a focused pass as a complete workspace pass.

## Record decisions and evidence once

Use the project's existing records. Put requirements and release scope in
their governing record, approval evidence with its decision, and user-visible
changes in the changelog. A handoff gives the next action and links to the
decision or evidence that supports it. Keep live progress out of standing
instructions and landing pages. Update another record only when its own
content changes.

Record the scope, checks, results and material limits once. Link to retained
CI, a lockfile diff, or an existing evidence entry when it proves the claim.
A short entry in the owning record is enough for a routine change. Save a
separate artifact when required evidence would otherwise be lost or someone
needs the raw data to reproduce or review a decision. Keep machine-readable
output when a tool, comparison, or audit consumes it. Retain required approvals,
failed results, exceptions, and exact-candidate acceptance evidence.

### Handoff and resume

Treat `handoff` and `handoff + git sync` as the same request in the starter
and both adopter lanes. Save and verify the continuation, then use the
project's Git sync procedure to review scope, run required checks, commit,
push and verify remote alignment. Use `handoff only` for a local save and
readback. If Git sync is blocked, retain the saved continuation and report the
blocker. Release publication requires its own authority.

Use the location the user names. Otherwise use the project's existing
continuation record. If there is no such record or the user asks for a separate
checkpoint, use the project's handoff location, with `docs/handoffs/` as the
fallback. Keep session state and resume pointers in the continuation records.
Reserve `README.md` and `AGENTS.md` for durable project documentation and
instructions. On `resume`, use the named record or the active project continuation.
If neither applies, use the owning workflow to select an applicable checkpoint.
Check live state and use archived handoffs as dated evidence. In the lite records
layout, `WORK.md` is the work and continuation view. Follow the project's record
authority when updating it.

For a lite project that adopts the
[live continuation workflow](../adoption-workflow.md#select-the-live-lite-continuation),
use `gzlite records resume` to inspect the selected target and revision. Use
`gzlite records handoff` with those identities to save and verify the update.
Resolve missing or ambiguous selection, stale observations and pending recovery
at the live record. Use archived checkpoints when explicitly requested or when
the governing workflow calls for one.

## Session-start freshness is a check

At work-session start, check project dependency/tool/starter/component freshness
against official sources, reusing recent dated evidence where still applicable.
Make one bounded check and flag stale/unavailable results; do not repeatedly
query during the same work. Do not rewrite pins, locks, environments or native
plugin state as a startup side effect, or block unrelated safe work solely
because a freshness source is unavailable.

Migrate in a separately authorized maintenance pass. Explicit maintenance/update
requests still follow the completed-migration binding; startup is an explicit
freshness-only context, not a maintenance request. Use gz-skills for the portable
procedure; add no starter-owned updater, schedule or dependency lifecycle.

## Starter checkout gates

For a full starter integration or release checkpoint, settle the candidate
inputs before running verification. Sync all groups when the environment
requires it. Count checks the normal commit hooks ran against the required
inputs and scope as local evidence. For an individual outstanding hook, run
`uv run --locked pre-commit run HOOK_ID --all-files`. Use the full standalone
hook command below when the entire local gate is outstanding.

```bash
uv sync --locked --all-groups --extra verification
uv run --locked pre-commit run --all-files
uv run --locked gzlite validate
uv build --no-sources
uv run --locked python tools/verify_distribution.py
```

`tools/verify_distribution.py` already exercises the records suite from an
isolated wheel install. Use `tools/verify_records_installation.py` for a host
that still needs that wheel's installed-records evidence. The hosted gate
verifies the exact pushed commit.

Keep the approved routine hooks limited to Ruff check, Ruff format, ty and
unittest. For an analyzer change, explicitly run the checker CLI tests covering
counting, portability, cognitive qualification and consumer gates:

```bash
uv run --locked --group hygiene python -m unittest discover -s tools/engineering -p "test_*.py" -v
```

For bundle changes, verify component pins and both marketplace catalogs. After
changes to any wheel-resource source (the bundle, either catalog, the adopter
fragment, either starter plugin manifest, the update skill and its Codex picker
metadata, or the architectural-decision policy), run
`uv run --locked python tools/package_resources.py`. Check parity with
`uv run --locked python tools/package_resources.py --check`. The unittest suite
also detects resource drift. Verify configuration, installed revisions, actual
native discovery and Backplane readiness separately.

## Starter Git synchronization

Work and commit directly on `main`. Do not create feature branches unless the
maintainer explicitly requests one. Preserve unrelated work and normal hooks.

When the user requests Git sync, follow this repository-owned procedure whether
or not gz-skills is installed or discoverable. An available upstream workflow
may assist; its absence does not excuse skipping these steps. Follow the user's
requested branch/PR scope. A local commit alone is not a completed sync.

1. Read project instructions and the current handoff. Inspect branch, worktree,
   staged/unstaged changes and upstream. Fetch the intended remote and inspect
   divergence before integrating changes. Preserve unrelated work; resolve
   relevant conflicts without destructive resets or force pushes.
   Before integrating a Codex conversion, follow the
   [first-pull procedure](../adoption.md#checkout-local-codex-activation).
   After integration check converted status even if older skills load.
   Apply only with separate activation and native preparation authority.
   For a changed tracked binding, check the snapshot immediately and use
   [publisher recovery](../structure.md#native-development-skills) if missing.
   Verify that fresh Codex `skills/list` results show enabled
   `gz-skills:gzs-git-sync`, `gz-skills:gzs-update-dependencies`,
   `superpowers:using-superpowers` and `gzlite:gzl-update` from the selected
   marketplace at root and nested paths. Compare installed revisions,
   outside discovery and user settings against the controls. Git Sync requires
   explicit invocation and may be absent from the implicit skill list.
   Report any discovery gap separately from Git alignment.
   [Fast-forward reproduction](../evidence/2026-12-13-codex-sync-replay.md)
2. Review the complete intended diff, including new files. Reconcile metadata,
   locks, catalogs and packaged copies when affected. Put material changes and
   results in their [owning records](#record-decisions-and-evidence-once).
   Stage only the reviewed scope; do not sweep unrelated files into the commit.
3. Use uv satisfying the checkout's minimum and the managed pinned Python.
   Do not replace a supported uv merely because it differs from CI's tested
   selection. If machine uv is below the floor, use a supported version through
   `uv tool run --from uv==<supported-version> uv ...`; record the actual version
   and ensure nested hooks resolve that selection. Run the repository gate and
   applicable changed-tool/analyzer checks. Keep the four routine hooks intact;
   do not bypass failing checks. For documentation-only edits, run fresh diff/
   reference checks and cite unchanged owning results by date and inputs as
   historical evidence; add no ceremonial tests. Keep the required integration gate.
4. Commit the reviewed changes with the normal hooks enabled. Push the intended
   branch using an ordinary push. If the remote advanced, fetch, reconcile and
   rerun affected checks before retrying; never overwrite remote work.
5. Verify remote branch SHA equals the intended local commit and observe CI for
   that exact SHA through completion. A prior commit's green run is insufficient.
   Fix failures within scope and repeat affected verification. If observation is
   unavailable, report CI as unverified rather than calling the sync fully
   verified. Recheck the final SHA after any evidence follow-up commit.
6. Confirm local/remote alignment and inspect the remaining worktree. Report
   branch/commit, push status, exact-commit CI link/result and any remaining
   changes or blockers. Reuse the existing CI run and link it where needed.

Report Git synchronization, release acceptance and publication separately.
Sync neither runs every deeper release analysis nor waives missing required
evidence. Known deferred work stays explicit. Do not tag, publish, install
plugins, or modify dependent repositories as an incidental sync action.
