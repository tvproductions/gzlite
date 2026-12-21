# Publisher dependency maintenance — December 21, 2026

The maintainer invoked `gz-skills:gzs-update-dependencies` in update mode.
The published baseline is GZ Lite v0.31.0 at
`07d99ad40c5afea2bef9e64ffb1be282c3de8dcd` (annotated tag target
`5d28ee37ea3d1aa06ee041713977ebcc42c5c7d6`). The work began and ended at
that commit; the worktree was clean before and after. Live authoritative
queries on December 21, 2026 found **no manifest, lock, runtime, CI, or
bundle change required**: every in-scope pin already matches the latest
stable upstream release, and all three locks already resolve maximally.
No version bump is warranted; version mirrors remain 0.31.0 and no pending
release target was created. Publication and Git push were not authorized
and were not performed.
[Published release](https://github.com/tvproductions/gzlite/releases/tag/v0.31.0) ·
[Bundle](../../bundle.json)

## Python packages (all at latest stable, PyPI)

| Package | Pin | Latest | Package | Pin | Latest |
| --- | --- | --- | --- | --- | --- |
| pydantic | 2.14.4 | 2.14.4 | deptry | 0.25.1 | 0.25.1 |
| pydantic-settings | 2.16.4 | 2.16.4 | detect-secrets | 1.5.0 | 1.5.0 |
| pyyaml | 6.0.5 | 6.0.5 | gz-mindload | 0.1.1 | 0.1.1 |
| unittest-parallel | 1.8.6 | 1.8.6 | import-linter | 2.18 | 2.18 |
| ruff | 0.17.8 | 0.17.8 | interrogate | 1.7.0 | 1.7.0 |
| ty | 1.5.0 | 1.5.0 | lizard | 1.26.2 | 1.26.2 |
| pre-commit | 4.7.0 | 4.7.0 | pip-audit | 2.10.1 | 2.10.1 |
| bandit | 1.9.4 | 1.9.4 | vulture | 2.16 | 2.16 |
| complexipy | 9.0.0 | 9.0.0 | uv_build | 0.14.0 | 0.14.0 |
| cosmic-ray | 8.9.0 | 8.9.0 | packaging | 26.4 | 26.4 |
| coverage | 7.18.0 | 7.18.0 | | | |

These pins cover the root `pyproject.toml` (runtime, verification, dev and
hygiene groups), `baselines/xplane/pyproject.toml`,
`examples/application_foundations/pyproject.toml`, and the
`examples/field-workspace` workspace. Test fixtures and historical
migration documents with older pins are not dependency surfaces.
[PyPI](https://pypi.org/)

## Runtimes, package manager, and automation

- CPython: 3.14.11 is the latest stable 3.14 patch and 3.12.16 the latest
  stable 3.12 patch; 3.15.3 is the latest stable minor, so the N-1 family
  policy keeps 3.14 for ordinary projects and 3.12 for XPPython3.
  `.python-version` files, CI `python-version`, and the shipped
  verification templates already use 3.14.11 / 3.12.16.
  [Python release index](https://www.python.org/ftp/python/)
- uv 0.14.0 is the latest stable release; CI already selects it and
  `required-version = ">=0.13.5"` remains minimum-only. Local uv is now
  0.14.0, closing the drift noted in the December 20 checkpoint.
  [uv release](https://github.com/astral-sh/uv/releases/tag/0.14.0)
- GitHub Actions: `actions/checkout` v7.0.1
  (`3d3c42e5…`) and `astral-sh/setup-uv` v10.4.2 (`36300bab…`) are latest
  stable; the pinned SHAs in both workflows already match their tags.
  Codex CLI stable 0.179.0 is latest (0.180.0 alphas are pre-releases),
  matching `codex-qualification.yml`. The shipped verification templates
  pin uv 0.14.0 / Python 3.14.11 with archive SHA-256s — unchanged.
  [Checkout](https://github.com/actions/checkout/releases/tag/v7.0.1) ·
  [Setup-uv](https://github.com/astral-sh/setup-uv/releases/tag/v10.4.2) ·
  [Codex](https://github.com/openai/codex/releases/tag/rust-v0.179.0)
- Bundle components: Superpowers v7.1.0
  (`522986da…`), gz-skills v0.16.4 (`c1dc0971…`), and deferred
  superpowers-backplane v0.4.0 (`0963ecd4…`) are latest stable; each
  bundle revision matches its upstream annotated tag target, and the
  `.agents` and `.claude-plugin` catalogs and `opencode.json` agree.
  Backplane stays deferred and disabled. The live publisher Codex
  bindings still use the tracked 0.20.0 catalog; rebinding needs separate
  authorization and fresh host qualification and was not attempted.
  [Superpowers](https://github.com/obra/superpowers/releases/tag/v7.1.0) ·
  [gz-skills](https://github.com/tvproductions/gz-skills/releases/tag/v0.16.4) ·
  [Backplane](https://github.com/tvproductions/superpowers-backplane/releases/tag/v0.4.0)
- OpenCode is user-owned, not project-managed: local v2.6.6 now matches
  upstream latest v2.6.6. No installation was performed.
  [OpenCode](https://github.com/anomalyco/opencode/releases/tag/v2.6.6)

## Lock and advisory verification

`uv lock --check` passed for the root, X-Plane, and field-workspace locks,
and `uv lock --upgrade --dry-run` reported “No lockfile changes detected”
for all three, so each lock already resolves maximally. An OSV batch query
over 90 distinct name/version pairs across the three locks returned zero
known advisories. [OSV batch query](https://google.github.io/osv.dev/post-v1-querybatch/)

## Verification run

- Root: `uv sync --locked --all-groups --extra verification` on Python
  3.14.11; installed pydantic 2.14.4, pydantic-settings 2.16.4, PyYAML
  6.0.5, ruff 0.17.8, ty 1.5.0, pre-commit 4.7.0. `gzlite validate` and
  `tools/package_resources.py --check` passed; `uv build --no-sources`
  plus `tools/verify_distribution.py` passed.
- Full publisher suite: `python -m unittest discover -s tests` — 586 tests
  passed, 2 skipped.
- X-Plane baseline: `tools/verify_xplane_baseline.py` passed on managed
  Python 3.12.16 (host embedded interpreter unverified, as recorded).
- Field workspace in an isolated copy named `field-workspace`: all four
  hooks passed after `uv sync --locked --all-groups --all-packages`
  (root sync alone does not install workspace members).

## Gaps and deferred items

- The publisher `pre-commit run --all-files` unittest hook failed locally
  before any change with “unsupported linked or non-regular input:
  .superpowers/sdd/starter-skill-prefix/checkout/.agents/skills/gzt-update-template”,
  a gitignored disposable checkout containing a symlink. The suite itself
  passes directly; the hook failure is pre-existing local state, not a
  dependency finding, and the disposable directory was left untouched.
  Clean-checkout CI owns this surface.
- Publisher binding maintenance (tracked 0.20.0 catalog → published
  7.1.0 / 0.16.4) and Windows / embedded XPPython3 host verification
  remain deferred pending separate authorization and host access.
  Superseded in part on the same day by the machine-1 qualification in
  [2026-12-21-publisher-binding-qualification.md](2026-12-21-publisher-binding-qualification.md);
  the tracked rebind still awaits a second machine and cutover approval.
- This receipt is uncommitted. Commit and push require separate Git sync
  authorization; publication requires its own release authority.
