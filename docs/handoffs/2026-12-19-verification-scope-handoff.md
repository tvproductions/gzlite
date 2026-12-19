# GZ Lite verification scope handoff — December 19, 2026

## Resume here

Review the bounded 0.28.0 candidate against the published v0.27.0 baseline.
Check the handoff commit on `main` and its exact GitHub CI result before
starting new verification. Use the smallest affected local checks for
routine work. If release preparation is authorized, follow the release
procedure and complete the release gate on the settled candidate.
[Selected scope](../../ROADMAP.md#0280-verification-scope) ·
[Verification policy](../engineering/verification-policy.md#verify-dependency-and-tool-updates) ·
[Release procedure](../versioning.md#preparing-and-publishing-a-release)

The candidate delivers focused local verification guidance to the publisher
and both adopter lanes. The publisher's commit hook selects focused checks
for bounded lockfile and instruction-resource changes. The three Python locks
carry filelock 4.7.0 and python-discovery 1.9.15. The evidence record owns the lock, compatibility,
advisory and installed-instruction checks, including limits on the results.
The published version mirrors remain at 0.27.0 pending release preparation.
[Maintenance evidence](../evidence/2026-12-19-dependency-maintenance.md) ·
[Published v0.27.0](https://github.com/tvproductions/gzlite/releases/tag/v0.27.0)

The prior native checkpoint remains the authority for OpenCode duplicate
handling, Windows CLI and embedded XPPython3 work. Backplane remains deferred.
The earlier roadmap stash and the two superseded preview drafts are local
and outside this save point.
[Native checkpoint](2026-12-17-mandatory-adopter-naming-layout-handoff.md#resume-here--december-19-2026)
