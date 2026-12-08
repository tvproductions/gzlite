---
name: gzl-update
description: Review or migrate a project's adopted GZ Lite template using the pinned gzlite release and fingerprint-reviewed previews. Use for template updates and version reviews.
---

# Update GZ Lite

On OpenCode, start the project session through `gzlite run-opencode`.

Work from the adopter root and follow its instructions. Resolve the selected
release at `tvproductions/gzlite`. Confirm that its annotated tag peels to the
full SHA advertised by the release. Use the same SHA for the command package
and the target of each preview. The
[adopter bridge](https://github.com/tvproductions/gzlite/blob/main/docs/migrating-from-gz-starter.md)
shows how to check the tag and run the pinned CLI through uv.

1. If the adopter has legacy state, preview
   `gzlite migrate --project . --starter-ref FULL_RELEASE_SHA` using the
   pinned CLI. Show the planned changes and findings. On approval, apply
   only the named migration fingerprint. Finish the migration before
   running freshen.
2. Preview `gzlite freshen --project . --starter-ref FULL_RELEASE_SHA`.
   Show the planned changes and findings. When the preview includes changes,
   apply only the named freshen fingerprint on approval. When the result is
   `current`, skip apply. That result covers managed repository files and pins.
   For either command, when the preview reports a changed Codex binding and
   native preparation is authorized, add `--prepare-native codex` to the apply.
   Check the returned `codex_native.status` and report a failed guard or rollback.
3. For an authorized update, continue after apply or a `current` result. Review
   the project diff and reconcile applicable findings, including the adopter's
   verifier pin if used. Run `gzlite status --project .` with the pinned CLI and
   `uv run --locked gzlite verify --project .` if the adopter uses the
   verification extra.
4. Follow the [host procedures](https://github.com/tvproductions/gzlite/blob/main/docs/adoption.md#updates-and-rollback)
   for each configured host. Preserve project activation scope and user defaults
   during any authorized native update. Verify installed revisions, effective project
   enablement and the selected skill sources in a fresh native session. Verify
   that the project selection stays scoped with an outside-project control.
   For Codex's missing marketplace snapshot, follow the
   [named marketplace refresh](https://github.com/tvproductions/gzlite/blob/main/docs/adoption.md#codex).
   On OpenCode, use `gzlite run-opencode`.
5. Report the repository and verifier results, then the discovery result by
   host. If a required host check is missing or fails, report native rollout
   as pending and identify the host and blocker. Report the rollout complete
   only when the required fresh-session checks pass.

A version or freshness review authorizes previews only. Stop on a changed
fingerprint and review the new plan before applying.
