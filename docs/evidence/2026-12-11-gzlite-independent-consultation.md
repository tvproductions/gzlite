# GZ Lite reconciled independent consultation — December 11, 2026

> **Advisory brief for the maintainer and authoring Codex session.** Synthesizes
> two independent read-only reviews (two separate frontier models; the second
> ran blinded to the first) of `gzlite` (`4226eb5`, `aff97bc` / `v0.21.0`,
> `4b18747`), `gz-mcp-lsp` (`13406ca`, pinned to `v0.19.0`), and
> `tvproductions/gzkit` (`v0.34.9`). This document is **not** an approved ADR,
> policy change, or authorization to implement, sync, or publish.

---

## 1. Live state & verification boundary

- **`gzlite`:** `main` is at `4b18747`, 1 commit ahead of `origin/main` (`aff97bc`). Annotated tag `v0.21.0` and the GitHub release target `aff97bc` (zero release assets); `gzlite release check --published` passes (`[]`). Publisher CI passed for `4226eb5` (`48858007929`) and `aff97bc` (`48860944499`); Windows qualification `48858017509` passed on `4226eb5` (`gzlite-0.20.2-py3-none-any.whl`, `SHA-256 446ebd4d...`). `v0.21.0` rebuilds from tag to `dbd3b98a...`, differing from `446ebd4d...` only in version-bearing resources and `dist-info`.
- **`gz-mcp-lsp`:** `main` equals `origin/main` at `13406ca` (no tags; 3-platform CI `47887788367` passed), with a 13-line uncommitted status-consolidation stub in `ROADMAP.md`.
- **Unverified (no retained local logs):** Local macOS hook runs, `pip-audit`, Codex discovery trials, and deeper-analyzer outputs are attested only by dated records; both reviews independently reproduced the `release_history.json` freshen failure and `.git` lock permission failure in isolated fixtures.

---

## 2. Preserve what works (do not weaken)

Both reviews independently confirmed that `gzlite`'s executable core is strong:
- Reproducible tag-bound builds and automated `release-integrity` checks (`gzlite release check`).
- Fingerprint-reviewed preview-before-apply (`gzlite freshen` / `localize`), which caught three active inherited Codex duplicates in `gz-mcp-lsp` `13406ca` without altering user defaults.
- Isolated wheel/sdist verification with negative controls (`tools/verify_distribution.py`) and exact-commit multi-platform CI.
- Optimistic stale-writer rejection with readback in `records` continuation, and separate exact-edition ADR approval for real architectural forks.
- A small, consistent 4-hook routine gate (`Ruff check`, `Ruff format`, `ty`, `unittest`).

---

## 3. Converged findings (ordered by impact)

1. **Unresolved & shadowed policy links in `AGENTS-gzlite.MD`.**
   - *Where:* `templates/AGENTS-gzlite.MD`, `gz-mcp-lsp/AGENTS-gzlite.MD:10-13`, `gz-mcp-lsp/AGENTS.md:5-7`.
   - *Observed:* Of 18 relative `docs/` files cited by `AGENTS-gzlite.MD`, 6 are missing locally in `gz-mcp-lsp` (including `docs/engineering/verification-policy.md`), 12 differ from `v0.19.0`, and 4 of 19 anchors are dead (including `#dependency-maintenance-means-completed-migration`). Ordinary adopters have no local `docs/` copies at all, forcing a separate starter checkout for every link.
   - *Fix (code):* Render every starter reference in `AGENTS-gzlite.MD` as a SHA-pinned URL (matching how ADR policy links are already rendered at lines 80–81), and have `gzlite status` report local `docs/` files that shadow those starter paths.

2. **`release_history.json` stops at `v0.19.0`, breaking clean `freshen` for `0.20.x` adopters.**
   - *Where:* `tools/build_release_history.py:45` (hard-codes `LAST_HISTORY_TAG`), `src/gzlite/resources/release_history.json`, `src/gzlite/freshen.py:322`, `src/gzlite/release_check.py`.
   - *Observed (reproduced in fixture):* Three releases (`0.20.0`, `0.20.1`, `0.20.2`) shipped missing from `release_history.json`. An untouched `0.20.2` adoption freshened with `0.21.0` falsely classifies `AGENTS-gzlite.MD` as locally edited, saves a backup under `.gzlite/migrated/`, and demands manual review. An untouched `0.19.0` control stays clean.
   - *Fix (code):* Derive published tags from Git dynamically in `build_release_history.py`, backfill `v0.20.0`–`v0.21.0`, and fail `gzlite release check` when any published tag `< current` is missing.

3. **`gzlite records` blocks itself in sandboxed `.git` directories (even on reads) and has a `git_drift` false positive.**
   - *Where:* `src/gzlite/records/transactions.py:61-62,117-123`, `src/gzlite/records/commands.py:119-129,204-216`, `src/gzlite/records/continuation.py:54-69`, `docs/adoption-workflow.md:297-302`.
   - *Observed (reproduced in fixture):* `commands.run()` unconditionally opens/creates `.git/gzlite-records/lock` (`O_RDWR | O_CREAT`) before dispatching, so write-protected `.git/` (Codex's default `workspace-write` sandbox) causes even read-only `resume` and `check` to exit 1 (`Permission denied`). Additionally, `commands.py` requires all 12 records files for continuation, and `handoff` records `HEAD` *before* the save is committed—so committing the saved handoff advances `HEAD` and makes `git_drift` turn `true` on every normal commit.
   - *Fix (code, under ADR-0014):* Make `resume`/`check` lock-free read-only; move write locking/journaling out of `.git/` (e.g., gitignored `.gzlite/` or atomic write); allow `resume`/`handoff` to operate on `WORK.md` alone without sidecars; compute `git_drift` against the commit that contains the save (or branch + content outside the save commit).

4. **Authority drift & status duplication across both repos.**
   - *Where:* `gzlite/AGENTS.md:3-4`, `gzlite/README.md:263-322`, `gzlite/ROADMAP.md` (1,146 lines; `## Next work` buried at L870), `gzlite/.codex/config.toml` (`0.20.0`), `gzlite/.claude/settings.json` (`0.16.0`); `gz-mcp-lsp/AGENTS.md:21-28`, `gz-mcp-lsp/docs/handoff.md:1-11`, `gz-mcp-lsp/README.md:156`.
   - *Observed:* `gzlite/AGENTS.md` still points to the pre-implementation Dec 11 handoff (which calls `0.20.2` published and continuation unverified); `gzlite/ROADMAP.md` stacks 869 lines of completed release logs above `## Next work`, letting the actual sequenced intentions go stale (listing shipped `0.17.0` `ty` enforcement first); `v0.21.0` release notes pair `4226eb5`'s Windows/macOS suites (`446ebd4d...`) beside `aff97bc`'s wheel digest (`dbd3b98a...`) even though no wheel asset is published. In `gz-mcp-lsp`, `AGENTS.md:21-28` contradicts itself in one paragraph and `docs/handoff.md` still anchors two commits back (`7f90fde`).
   - *Fix (prose deletion + host rebind):* Enforce zero inline live status in `AGENTS.md`/`README.md`, move completed release logs out of `ROADMAP.md` and `docs/versioning.md` into `CHANGELOG.md`/archive, drop unattached wheel digests from GitHub release notes, and drop dated-handoff links in favor of one live continuation pointer.

5. **Over-verification on unchanged inputs & 11:1 receipt churn.**
   - *Where:* `gz-mcp-lsp` `13406ca`, `docs/evidence/2026-12-07-dependency-update.{md,json}`, `.pre-commit-config.yaml`; `gzlite` `4226eb5` → `aff97bc` → `4b18747`, `.github/workflows/check.yml`.
   - *Observed:* For 3 transitive `mcp` bumps + 3 Codex disable lines (18 lines), `13406ca` wrote 203 lines of records (including a 102-package JSON dump with 99 unchanged rows and no consumer) and re-ran 6 unchanged deeper analyzers (Lizard, C901, deptry, 4 import contracts, 42 cognitive fixtures + 624 functions) on code untouched since `7c1b7fd` 18 hours earlier. Since Nov 14, `gz-mcp-lsp` added 1,546 evidence lines vs. 401 product lines. Also note: `uvicorn 0.56.0` was locked ~4 hours after upload; consider a brief cooling-off window in `docs/baseline-policy.md`.
   - *Fix (prose deletion + hook/CI scoping):* In lite mode, `git` commit + `uv.lock` diff + CI run URL *is* the routine maintenance record; write a standalone receipt only for failures, exceptions, or tool-consumed data. Scope `xplane-baseline` CI and adopter `.pre-commit-config.yaml` hooks by relevant file paths.

---

## 4. Target architecture: `gzlite` (lightweight) vs. `gzkit` (heavyweight)

`gzlite` currently tracks ~34,800 Markdown lines vs. ~10,200 source lines (`records/` alone is 27% of source). Re-anchor `gzlite` as the genuinely lightweight cousin of `gzkit`:

| Document | Owns | Does *not* own |
| --- | --- | --- |
| **PRD** (`docs/PRD.md`, optional brief in `0.x`; required for `1.0.0`/majors) | Big picture: product outcomes, boundaries, non-goals | Sequencing, design details, session state |
| **`ROADMAP.md`** | **Sequenced intentions:** active release target, ordered next work, explicit deferrals | Completed release logs, digests, trial narratives |
| **Specs & ADRs** | Design and approved architectural decisions | Live status or release history |
| **`WORK.md`** | **Single live continuation:** next action or blocker, replaced on each save | Standing rules, full roadmap, dated archives |
| **`CHANGELOG.md` + Git + CI** | Completed release history, exact SHAs, and verification proof | Future intentions or session state |
| **`AGENTS.md` / `README.md`** | Standing rules, architecture overview, and links above | **Zero** inline live milestone/release/handoff status |

### Sidecars (`ADR-0005` / `.gzlite/records/`) & Backplane verdict
- **Default lite:** Plain Markdown using the ownership table above; `WORK.md` `resume`/`handoff` works standalone with zero sidecars.
- **JSON sidecars (SP-BP onboarding bridge):** Keep `.gzlite/records/` **opt-in and progressive with `gzlite-records/v1` frozen**—do not require all 12 paths (`records init` per artifact), add zero new schema fields until a real Backplane importer's acceptance test defines `v2` (Backplane `v0.4.0` currently has zero consumers of `gzlite-records`), and keep Rosette intact. Remove typed commit records and Issue Artifacts from `gzlite`'s roadmap (they belong to `gzkit`/Backplane).
- **Backplane:** Do **not** prioritize. Every observed failure is single-maintainer, single-checkout authority drift. Revisit Backplane only when (1) a second concurrent writer exists (person, machine, or parallel agent), **and** (2) a real Backplane importer accepts Rosette's 12 records with verified arrival.

---

## 5. Reconciled execution plan (for maintainer authorization)

### Track 1 — Immediate mechanical fixes (no new ADR required)
1. Fix `tools/build_release_history.py` to derive published tags from Git, backfill `v0.20.0`–`v0.21.0`, and fail `gzlite release check` when any published tag is missing.
2. Render every starter `docs/` link in `templates/AGENTS-gzlite.MD` as a SHA-pinned URL (regenerating packaged mirrors) and have `gzlite status` report shadowing local `docs/` files.
3. Push/reconcile local `4b18747`; drop unattached wheel digests from release notes; move completed release logs out of `gzlite/ROADMAP.md` and `docs/versioning.md` into `CHANGELOG.md`/archive; remove stale status bullets from `gzlite/README.md` (`L263-L322`); scope `xplane-baseline` CI by path.
4. Put `templates/AGENTS-gzlite.MD` on a diet (toward ~80–100 enforceable lines) and make explicit that clean routine adopter maintenance uses commit + lock diff + CI link rather than standalone Markdown/JSON receipts.

### Track 2 — Draft & approve ADR-0014 (separate explicit approval before coding)
1. Draft a concise **`gzlite` product brief / draft `1.0.0` PRD** locking in the `gzlite` vs. `gzkit` boundary and non-goals.
2. Draft **ADR-0014** (superseding `ADR-0005` ed. 3 and amending `ADR-0013` ed. 2):
   - Plain-Markdown lite default + standalone, lock-free-read, sandbox-safe `WORK.md` `resume`/`handoff` + `git_drift` fix.
   - Freeze `gzlite-records/v1` as opt-in/progressive per artifact until a real Backplane importer defines `v2`.
3. Implement after explicit human approval of the exact ADR-0014 text.

### Track 3 — Adopter pilot & falsifiable acceptance test on `gz-mcp-lsp`
Freshen `gz-mcp-lsp` to the updated release, delete its stale copied starter `docs/` and inline status paragraphs, adopt standalone `WORK.md`, and scope its `.pre-commit-config.yaml` hooks by path. Then run the next real task inside a default Codex `workspace-write` session and open a **fresh session** with no chat history:
1. **`gzlite status` test:** Zero shadowed or unresolved starter references (down from 6 missing files, 12 differing files, 4 dead anchors), and the session cites the pinned starter URL directly without reading local stale copies.
2. **Sandbox & continuation test:** Both `resume` and `handoff` succeed inside default Codex `workspace-write` with zero profile overrides or terminal fallbacks, and committing the saved handoff does not falsely trigger `git_drift`.
3. **Fresh-session & cost test:** A fresh session identifies the next authorized action and release blockers from one `resume` call + linked `ROADMAP.md`, and a routine dependency refresh touches only changed technical files + `CHANGELOG.md` + `WORK.md` (zero unconsumed JSON inventories, zero reruns of unchanged deeper analyzers).
