# Keep Codex skills available across Git updates

Approved design · December 13, 2026 · [ADR-0016 edition 1](../../decisions/ADR-0016-001-separate-codex-activation-from-git.md)

## Goal and boundaries

After conversion, a normal fast-forward that changes the selected catalog must leave working skills available until this checkout verifies the replacement. Cover GZ Lite and consenting Python adopters in both lanes. Keep normal Git clients, existing plugin identities, disabled Backplane and current release ownership. No host patch, new Git hook, user configuration change, self-adoption or changes to GZ Skills. One independently stored working directory per machine is required.

## Approaches

The maintainer chose local activation plus guarded preparation. Recovery after the fact can leave the recovery skill unavailable. A sync wrapper alone misses direct pulls. Local activation trades one setup step per checkout for independence from Git client choice. The [incident replay](../../evidence/2026-12-13-codex-sync-replay.md) establishes the failure mode.

## Desired and effective state

For converted projects, move the reviewed project configuration to tracked `.codex/config.source.toml`. Preserve shared settings there. Keep effective `.codex/config.toml` ignored and local. Never copy private local values to Git. Use the source's marketplace name, canonical repository, full release commit and explicit enablement. Verify against the annotated release and its catalogs. The publisher may select an earlier qualified catalog than its development bundle. Adopters retain their existing provenance and ownership rules.

Expose a project-scoped `gzlite` operation usable without loaded skills from a trusted, independently verified installation. Default to read-only status and preview. Report desired and effective pins, actual discovery, missing prerequisites and conflicts. Show a redacted diff and fingerprint. Explicit apply accepts the reviewed fingerprint and separate native preparation authority. An authorized managed sync may reconcile within that authority. Otherwise report pending and leave the current file untouched. An ordinary pull runs no code. On next project startup, check status and surface drift even if older skills load successfully. Refuse work requiring the new selection until verified.

## Transition

1. Ship tooling and recovery instructions first, retaining existing tracked bindings and file-only workflows. Require explicit opt-in per project. Check for competing settings, tracked paths, unsafe links, local edits and unsupported hosts. Preserve existing project instructions. No new adopter lock in the publisher.
2. For a coordinated cutover, preview and save the verified prior file and source commit locally outside tracked paths on each checkout. Require recovery tooling independent of the marketplace. Prepare the new snapshot before integration. Move shared settings into the source file and ignore only the effective path in the reviewed conversion commit. Recreate and verify the local file immediately after integration. A raw pull that skips preparation can remove the tracked file. Recover from the last tracked Git blob after review, or from the preserved backup. Never guess lost uncommitted content. Keep this one-time gap explicit and block rollout until demonstrated.
3. New clones bootstrap from reviewed source. Keep existing nonconverted projects supported. Update affected publisher instructions, onboarding, drift checks, migrate, freshen, localize, generated artifacts and tests together. Converted flows change the tracked selection through review and use the same local reconciliation. File-only results never claim activation.

## Reconciliation

Reuse the Codex native preparation and verification logic in `src/gzlite/codex_native.py`. Use temporary invocation settings to verify the selected snapshot, exact installed plugin sources and complete unique enabled skill set. Compare fresh root, nested and outside probes. Fail closed on untrusted sources, unavailable prerequisites, duplicate sources or user-level changes. Retain prior caches.

Serialize per checkout. Recheck HEAD, source, local file, trust and fingerprints before replacing. Keep a private local recovery copy, prior source identity and candidate digest until verified. Three-way merge shared settings against the last applied source and local file. Preserve local edits and comments, refuse overlapping edits, and require review of any changed activation. Never execute unreviewed settings from an incoming commit. Use same-directory atomic replacement and durable recovery metadata. Check again without overrides. On failure or interruption restore the old bytes or prior absence only if the candidate still owns the path. On concurrent edits preserve both versions and show manual recovery. Retry safely. Do not rewind Git.

## Acceptance

- Reproduce old-only failure before the fix. Test empty, old-only and prepared profiles on separate clones. Validate the one-time migration including a skipped preparation, recovery without skills, fresh clone and subsequent direct pulls and managed syncs.
- Confirm desired and effective versions can differ visibly. Check explicit Git Sync, dependency checking, GZ Lite update and Superpowers by source in fresh root and nested processes. Compare outside inventory and user settings before and after.
- Exercise offline preparation, tampered pins, stale review, competing writes, settings conflicts, interrupted replacement, failed discovery, rollback failure and retry. Prove byte preservation and no activation side effects on preview.
- Run public CLI unittest coverage, both adopter lanes, packaged artifact and checkout gates. Require two independent machines for cross-machine acceptance. Report CLI and Desktop separately. No guarantee for old branches that track the effective path, intentional deletion of ignored files or eviction of the working snapshot.

## Delivery

Proposed compatible minor work under the pending 0.22.0 target, subject to scope review. Keep the 0.21.2 mirrors until release preparation. Preserve legacy interfaces. Reassess versioning before any incompatible change. Builder chooses command spelling, internal modules and test fixtures. Stop if Codex cannot honor the separation or if safe preservation cannot be proven.

## Review clarifications

- Project instructions request the startup check. GZ Lite enforces readiness on its own operations that require the new selection. Always permit diagnosis and recovery. Direct Codex invocations and Desktop remain outside that enforcement boundary.
- Preserve local disables. A conflicting local activation choice blocks apply until the maintainer separately reconciles it through explicit project-scoped review. A fingerprint alone cannot override it.
- Stage the tooling and instructions first. Publisher conversion is a separate rollout gated by two-machine qualification and a coordinated recovery plan. The tooling release need not convert the publisher. Keep the proposed release scope separate from approval to cut over.
