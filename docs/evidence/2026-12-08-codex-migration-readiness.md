# Codex migration readiness verification — December 8, 2026

Published **0.19.0** at `300fdf596d9109bc78a12272b458358e31162a9f` is the
baseline for the **0.20.0 minor** migration guard. The development checkout
retains the 0.19.0 package, bundle and plugin mirrors pending release
preparation. The release also includes the tooling updates first scoped for
0.19.1. Those updates have their own verification receipt.
[ADR-0011 edition 1](../decisions/ADR-0011-001-verify-codex-before-accepting-a-migrated-binding.md) ·
[Release scope](https://github.com/tvproductions/gzlite/blob/b8d7e65e68d18fed488c555f98b82aeece934f27/ROADMAP.md#selected-0200-scope--codex-migration-readiness)

## Native checks

Used Codex CLI 0.174.0 on macOS ARM64, managed CPython 3.14.10 and uv 0.13.9.
Ran the verification in disposable trusted projects and isolated Codex profiles.
The previously published catalogs provided immutable test inputs: 0.18.2 at
`d0445f7a41153415d01c5f0b803117c3b1261546` and 0.19.0 at
`300fdf596d9109bc78a12272b458358e31162a9f`.

- An empty profile and a profile with only the 0.18.2 catalog each passed
  guarded `freshen` to the 0.19.0 catalog. The old-only profile retained the
  previous catalog and its user configuration stayed byte-identical.
  An isolated installation of the development wheel also passed with a cold
  profile. It reported 37 verified skill paths and a repeated preview returned
  `current` with no writes.
- With the 0.19.0 catalog already present, removed only the gz-skills checkout
  from a disposable profile. An ordinary named refresh reported no upgraded
  roots. The guarded migration refreshed the same named catalog at the same
  SHA using the equivalent URL spelling and restored the canonical source
  spelling. Fresh discovery verified 37 enabled skill paths. A second legacy
  migration with the prepared cache verified the same inventory without a refresh.
- Exact installed source verification saw both GZ Lite's copied plugin and
  the pinned Git checkouts for gz-skills and Superpowers. The full inventory
  matched at the root and in a nested directory. The outside control retained
  its previous configuration and enabled skills. Backplane stayed disabled.
- In a disposable publisher fixture, invocation-only preparation left the
  prior config in place. The candidate then passed the fresh root, nested and
  outside checks without creating adopter state. The actual publisher binding
  still selects 0.18.2.
- An untrusted Codex project refused before creating a candidate cache. The
  project config, bundle lock and isolated user config kept their original bytes.

## Failure controls and limits

Public CLI tests cover missing Codex, absence of a Codex binding, a conflicting
outside activation, a wrong catalog revision, stale input before and during
preparation, and failed verification after file writes. They check that the
prior state is preserved or restored and saved copies remain. Additional tests
reject missing, unexpected and duplicate skills and exercise discovery through
a launcher wrapper. File-only applies still report pending Codex readiness
when discovery changes.

Catalog validation, generated-resource parity, the wheel and source build, and
the isolated installed-distribution verifier passed. The valid bundle, package
metadata and plugin manifests all report the published version 0.19.0.
The unittest suite ran 442 tests with two platform skips and no test failures.
The four-hook gate passed on the subsequent unchanged-tree run.

The tests use published source snapshots and an unreleased implementation.
They do not qualify a future 0.20.0 package or the desktop's normal startup.
Other Codex platforms and builds, the desktop picker, Claude Code, OpenCode,
Backplane readiness, and the embedded XPPython3 runtime remain unverified.
