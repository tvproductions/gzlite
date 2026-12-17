# Claude Code project discovery on macOS ARM64 — December 17, 2026

The maintainer authorized the three project-scoped installations in a
disposable GZ Lite checkout. The test used Claude Code 2.1.351 on macOS 26.6.2
and publisher commit `e6d01035694eb9b374d52a6f46dd0c8012558519`. The published
baseline is `v0.26.0` at `e262de8495a8c1e75c03095137ad286bb2988f84`.
This qualification evidence records existing behavior and leaves the next
release target unselected.
[Native work and fallback](https://github.com/tvproductions/gzlite/blob/e6d01035694eb9b374d52a6f46dd0c8012558519/docs/handoffs/2026-12-17-gzlite-naming-pilot-and-native-discovery-handoff.md) ·
[Published release](https://github.com/tvproductions/gzlite/releases/tag/v0.26.0)

The normal profile already registered `gzlite-0-16-0` at its selected
catalog revision. The disposable profile started with a copy of that pinned
catalog and no installations from it. Each `claude plugin install
PLUGIN@gzlite-0-16-0 --scope project` succeeded. The installation registry
reported the disposable checkout path, project scope, and these exact
revisions. The installed skill directories matched the pinned source bytes.

| Plugin | Installed version | Installed source revision |
| --- | --- | --- |
| GZ Lite | `0.16.0` | `887d5363f44fbb33043138f9a5c347e6b5829705` |
| Superpowers | `7.0.2` | `22f0b463e7a5e579904dd6211a520321035526f7` |
| gz-skills | `0.15.1` | `217ae5eca2817b21c7668093929c9848b5ec60d8` |

Fresh Claude Code streaming sessions returned these inventories in the
successful `initialize` response. The 37 selected commands included exactly
one each of `gzlite:gzl-update`, `superpowers:using-superpowers`, and
`gz-skills:gzs-update-dependencies`.

| Session directory | Explicit additional directory | Selected commands |
| --- | --- | ---: |
| Checkout root | None | 37 |
| `src/` | None | 0 |
| `src/` | Checkout root via `--add-dir` | Same 37 as the root |
| Unrelated directory | None | 0 |

The plugin inventory reported the three installs enabled at the root and
disabled from plain `src/` and the unrelated directory. Backplane exposed
zero commands in all four sessions. The normal profile's marketplace and
installation registry checksums matched before and after the trial. The
disposable checkout stayed clean.

A read-only `/gzlite:gzl-update` invocation from the root used a local
Anthropic API stub with tools disabled. Claude Code exited successfully and
sent one request containing the released skill text, including the matching
full-SHA rule and the changed-fingerprint review rule. The stub supplied the
response. This verifies delivery of skill text to the model request boundary.
Hosted model behavior remains unverified.

Automatic nested discovery remains open. A fresh session launched from
`src/` can add the checkout root explicitly when discovery is needed. Codex
Desktop remains unverified because the automation host denied access to the
app. This run provides no additional OpenCode, XPPython3 or Backplane
acceptance evidence.
