# Migrate or update an adopter to GZ Lite

Choose a [published GZ Lite release](https://github.com/tvproductions/gzlite/releases).
Use 0.15.0 or later for the move to `AGENTS-gzlite.MD`. Both 0.14.x releases can
migrate the legacy state and retain the earlier fragment name. Confirm the exact
commit behind the annotated tag and use its full SHA for every command.
Run from each adopter root under that project's instructions with a clean
Git worktree. Review and apply each project's own fingerprint.

Use `migrate` for a recognized `.skills-first/` or `.gz-starter/` lock,
and `freshen` for an existing `.gzlite/` lock. Projects adopting for the
first time use [configure](adoption-workflow.md#apply-project-configuration).

For an assistant handling the migration, use this instruction.

> Use the selected published gzlite commit and the adopter's project instructions.
> Show me the migration preview and its fingerprint. Apply that preview only
> when I name its fingerprint. Then show the freshen preview for separate
> approval. Check the resulting lock, project diff, status and verifier output.

## Verify the release and preview the move

```console
gh release view RELEASE_TAG --repo tvproductions/gzlite --json tagName,targetCommitish
git ls-remote --tags https://github.com/tvproductions/gzlite.git "refs/tags/RELEASE_TAG*"
```

Substitute the selected tag for `RELEASE_TAG`. Confirm the peeled commit on the
`refs/tags/RELEASE_TAG^{}` line equals the full release target. Replace
`FULL_RELEASE_SHA` in the following commands.
uv runs the named release using managed Python 3.14. Keep the same release SHA
throughout the operation.

```console
uvx --managed-python --python 3.14 --from "gzlite @ git+https://github.com/tvproductions/gzlite.git@FULL_RELEASE_SHA" gzlite migrate --project . --starter-ref FULL_RELEASE_SHA
```

Review the planned writes, preserved files and findings. If the maintainer
accepts the preview, repeat the same command with
`--apply --fingerprint REVIEWED_MIGRATE_FINGERPRINT`. Stop and review again
if the fingerprint changes. Keep the migration's saved copies until the
tracked project diff has been reviewed. The 0.15.0 plan includes the managed
fragment rename and updates the generated link in `AGENTS.md`. Review remaining
legacy links in project-owned guidance and reconcile any different destination
file before taking a fresh preview.

## Preview the release reconciliation

If the adopter already has `.gzlite/` state, start here after
verifying the release. Review any renamed skill references listed in the
findings and update project-owned guidance separately.

For a known historical lock and an existing `AGENTS-gzlite.MD`, check
the verified target's `gzlite freshen --help`. If it offers `--candidate`,
you can [review a private merge and retain undo](updating.md#review-and-undo-an-update)
before changing live instructions. Choose this path before applying.
The ordinary preview below uses its own fingerprint and provides no update ID.

```console
uvx --managed-python --python 3.14 --from "gzlite @ git+https://github.com/tvproductions/gzlite.git@FULL_RELEASE_SHA" gzlite freshen --project . --starter-ref FULL_RELEASE_SHA
```

Review this preview independently. If `replaced` lists `AGENTS-gzlite.MD`
with `why` set to `edited`, apply will save the local file at `saved_to`
and make the target instructions active. The preview does not show which
lines conflict. [Compare the original, local and target instructions](updating.md#canonical-sequence)
and decide how to retain project rules before accepting the fingerprint.
If you edit the inputs, preview again. After applying, verify the retained
rules in the project's active instructions before retiring any saved copy.

When the preview includes changes, apply with
`--apply --fingerprint REVIEWED_FRESHEN_FINGERPRINT` only if the maintainer
accepts this fingerprint. When the result is `current`, skip apply. For an
authorized update, review `.gzlite/bundle.lock.json`, the project diff and
applicable findings on either path. Run `gzlite status --project .` using the
same pinned command prefix. For adopters already using the verification extra, reconcile the
project's verifier dependency and lock as shown in the findings, then run
`uv run --locked gzlite verify --project .`.

uv commonly stores the verifier requirement as `gz-starter[verification]`
in the development group plus a `gz-starter` entry in `[tool.uv.sources]`.
If that form remains after migration, change the requirement to
`gzlite[verification]`, rename the source key to `gzlite`, and set its
`git` URL to `https://github.com/tvproductions/gzlite.git` and its `rev`
to the verified full release SHA. Keep existing markers and unrelated group
entries. Run `uv lock`, inspect the diff, then run the locked verifier.

The preview can report older untagged GZ Starter revisions supported by the
embedded migration history. The new target must be tagged. A `current` result
covers managed repository files and pins. For an authorized update, follow the
native procedures and verify skill discovery in a fresh session for every
configured host, including when the repository already reports `current`.
Record the loaded source or the specific blocker for each host.
[Codex discovery and named marketplace refresh](adoption.md#codex) ·
[Claude Code installation and discovery](adoption.md#claude-code) ·
[OpenCode discovery](adoption.md#opencode)

## Prepare Codex during a reviewed apply

From GZ Lite 0.20.0, inspect the preview's `codex_native` field. It identifies
the candidate marketplace and full SHA and reports whether discovery changes.
For a trusted Codex project, include `--prepare-native codex` together with
`--apply --fingerprint REVIEWED_FINGERPRINT` when the maintainer authorizes
native preparation. Use this with either `migrate` or `freshen` and the same
pinned command and project used for preview.

The guard prepares the named marketplace while the previous binding is active.
It checks installed revisions and skill discovery, checks the fingerprint again,
then applies the files. It checks fresh discovery at the project root and a
nested directory before closing rollback. Read `codex_native.status` for the
native result. When verification fails after apply, the guard restores the
prior binding and keeps saved copies. When cleanup or rollback needs attention,
follow the reported paths. The Codex cache may retain prepared files after a
failed migration.

Ordinary file-only apply reports Codex as `pending` when discovery changes.
Use the [manual Codex procedure](adoption.md#codex) when the supported native
checks cannot run. Check the desktop separately if you use it. The guard
covers the current migration and fresh backend processes. It cannot certify
discovery in an already-open chat or a later startup.

Starting with 0.16.0, the preview retires managed `gzl-update` and
`update-gz-template` copies, saving edits under `.gzlite/migrated/`. Install
the `gzlite` plugin at project scope on Claude Code and Codex using the
applicable host procedure. On OpenCode, use `gzlite run-opencode` for discovery.
Use this guide directly when the old skill is absent.

For the verifier, prefer `uv run --locked gzlite verify --project .` in the
unittest hook and the shipped verification workflow. Use `[tool.gzlite.verify]`
for an explicit discovery layout. GZ Lite 0.15.0 also accepts the equivalent
legacy declarations, so you can review those project-owned changes separately.
