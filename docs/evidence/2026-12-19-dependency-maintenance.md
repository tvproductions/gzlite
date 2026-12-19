# Publisher dependency maintenance — December 19, 2026

The maintainer invoked `gz-skills:gzs-update-dependencies` in update mode.
The published baseline is GZ Lite v0.27.0 at
`6d6b8bedf0e09e62d25f59578e495f25b7ba2727`. The work began at publisher
`main` commit `295459ba7960b10d27d28bad0b78bc990511ceae`. The compatible
tooling refresh initially selected 0.27.1 and now belongs to the
[0.28.0 verification scope](../../ROADMAP.md#0280-verification-scope).
Publication and exact-commit CI are pending. The bundle, package, plugin
manifests, and CLI report 0.27.0 for the published baseline.
[Published release](https://github.com/tvproductions/gzlite/releases/tag/v0.27.0)

## Selections

uv 0.14.0 resolved the [publisher lock](../../uv.lock), [standalone X-Plane
lock](../../baselines/xplane/uv.lock), and [worked workspace
lock](../../examples/field-workspace/uv.lock). All three applied the same
two transitive upgrades through their existing virtualenv path.

| Package | Previous | Current | Relevant change |
| --- | --- | --- | --- |
| filelock | 4.6.2 | 4.7.0 | Windows soft-lock marker permissions and option consistency for reused soft read/write locks |
| python-discovery | 1.9.14 | 1.9.15 | Architecture matching for macOS universal2 interpreters and executable detection in POSIX debug logs |

[filelock release](https://github.com/tox-dev/filelock/releases/tag/4.7.0) ·
[python-discovery release](https://github.com/tox-dev/python-discovery/releases/tag/1.9.15)

PyPI showed current, non-yanked selections for all 81 distinct registry
packages, including the build backend. OSV returned zero known advisories
for the 81 exact name/version pairs. The second upgrade resolution was
stable across all three locks. [OSV batch query](https://google.github.io/osv.dev/post-v1-querybatch/)

CPython 3.15.3 was the newest stable family. The standard and worked
workspace environments used the N-1 family at managed 3.14.11. The
standalone X-Plane environment used managed 3.12.16. These are the latest
patches in their approved families. uv and uv_build remain at 0.14.0. The
minimum for callers stays uv 0.13.5.
[CPython release index](https://www.python.org/downloads/) ·
[Astral managed builds](https://github.com/astral-sh/python-build-standalone/releases/tag/20261215) ·
[uv release](https://github.com/astral-sh/uv/releases/tag/0.14.0)

The CI pins for actions/checkout 7.0.1, setup-uv 10.4.2, and Codex CLI
0.179.0 matched the latest stable releases. The bundle matched the immutable
upstream releases for Superpowers 7.1.0, gz-skills 0.16.3, and disabled
Backplane 0.4.0. The live publisher development bindings have their own
qualified catalog selection and activation procedure. OpenCode 2.6.4 is
available upstream. The local 2.2.0 executable is user-owned, and the 2.5.1
invocation receipt applies to that tested release.
[CI pins](../../.github/workflows/check.yml) ·
[Codex qualification pin](../../.github/workflows/codex-qualification.yml) ·
[Bundle](../../bundle.json) ·
[Native binding procedure](../structure.md#native-development-skills) ·
[OpenCode release](https://github.com/anomalyco/opencode/releases/tag/v2.6.4) ·
[OpenCode receipt](2026-12-17-opencode-nested-discovery.md#december-19-invocation-check)

## Compatibility and verification

The publisher's Ruff lint and format checks, ty, bundle validation, and
published release integrity check passed. The source-independent sdist and
wheel built, and the wheel installed outside the checkout and reported
0.27.0. During the maintainer's review of verification cost, the local
publisher unittest hook was stopped. The full publisher gate and the
installed distribution behavior suite are incomplete. Release acceptance
remains pending.

The release-commit test matrices passed upstream for both packages, including
Windows jobs. An earlier python-discovery run on that same commit timed out
fetching the Ruff hook. Its later scheduled run passed all 22 jobs.
[filelock checks](https://github.com/tox-dev/filelock/actions/runs/50411517626) ·
[python-discovery timeout](https://github.com/tox-dev/python-discovery/actions/runs/50410261348) ·
[python-discovery check](https://github.com/tox-dev/python-discovery/actions/runs/50500087281)

The worked workspace passed all four hooks. Its three source-independent
wheels built and installed together in a clean 3.14.11 environment, where
`field-report` returned `field-report: 5`. The first workspace check
rejected the disposable folder name. The checks passed when the copy used the
required `field-workspace` directory name.

The standalone X-Plane baseline passed on managed 3.12.16, including
creation of a separate virtualenv with the updated transitive packages. The
publisher also created a clean virtualenv on managed 3.14.11.
Embedded XPPython3 behavior remains unverified. The maintainer will revisit
it when an embedded host is available.

The publisher's gz-mindload 0.1.1 passed all 42 qualification cases. It
scored 1,549 functions across `src`, `tests`, and `tools` with a maximum
of 15 and zero violations or errors. This matches the 0.27.0 release
measurement after remediation of the earlier 60 violations. Ruff C901 and
packaged-resource parity also passed.
[Prior cognitive baseline](2026-12-14-gz-mindload-qualification.md) ·
[0.27.0 remediation](../handoffs/2026-12-17-mandatory-adopter-naming-layout-handoff.md#0270-acceptance-follow-up)

The CPython 3.14 API review found no application code affected by the lock
refresh. In particular, `Path.copy` could simplify some file adapters, but
adopting it here would introduce symlink and overwrite behavior to reverify
without benefiting dependency resolution. The standalone host baseline
remains on Python 3.12 APIs.
[Python 3.14 opportunity guide](../engineering/python314-opportunities.md) ·
[Python 3.12 pathlib](https://docs.python.org/3.12/library/pathlib.html)

## Verification policy correction

The maintainer requested a shared correction after the full local gate
delayed this bounded update. The [verification policy](../engineering/verification-policy.md#verify-dependency-and-tool-updates)
now uses lock, installation and changed-consumer evidence for routine
maintenance. The checks recorded above cover the two changed packages.
Normal commit hooks and exact-commit CI keep their existing integration
roles. First adoption, broad or uncertain changes and release acceptance
still require the applicable full local gate.

The focused adopter-generation and resource-parity tests passed. A
source-independent build installed in a clean CPython 3.14.11 environment
and generated the exact revised instructions, with the expected ADR link
substitutions, in an invented adopter. The publisher and both adopter lanes
resolve the same documented verification rule.

The first save-point attempt exposed the remaining cost in the publisher's
commit hook. Its earlier selector sent this maintenance diff to the full
unittest suite. The corrected hook selects the lock and instruction checks
for the bounded diff. Nine checks passed on that selection, and the
all-files input still selected full discovery for CI.

The consistency review used gz-skills at
`e63ab8f091756ba99c56799e837eafa59b8a5d51` and Backplane at
`b84295403bf74d053b1b50edc2ab595baa7deaa7`. The portable gz-skills workflow
defers to the governing project's required checks. Backplane's publisher
guidance still directs dependency changes to its full applicable gate.
Backplane's binding needs review against the new source when it is published.
[gz-skills verification procedure](https://github.com/tvproductions/gz-skills/blob/e63ab8f091756ba99c56799e837eafa59b8a5d51/skills/gzs-update-dependencies/SKILL.md) ·
[Backplane publisher guidance](https://github.com/tvproductions/superpowers-backplane/blob/b84295403bf74d053b1b50edc2ab595baa7deaa7/docs/engineering/python.md)
