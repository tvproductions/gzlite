# OpenCode nested server discovery on macOS ARM64 — December 17, 2026

This check extends the earlier workspace-root qualification at publisher
commit `e6d01035694eb9b374d52a6f46dd0c8012558519`. It used OpenCode 2.5.1
on macOS 26.6.2 and a disposable checkout. The release archive matched
GitHub's published SHA-256 digest. The published GZ Lite baseline is
`v0.26.0` at `e262de8495a8c1e75c03095137ad286bb2988f84`. This evidence
leaves the next release target unselected.
[Workspace-root qualification](https://github.com/tvproductions/gzlite/blob/e6d01035694eb9b374d52a6f46dd0c8012558519/docs/evidence/2026-12-17-native-platform-discovery.md#opencode-251-passed-at-the-workspace-root) ·
[OpenCode release](https://github.com/anomalyco/opencode/releases/tag/v2.5.1)

Each case started a separate private loopback server with isolated runtime
state. The scoped cases used `gzlite run-opencode --project ROOT`. A test
wrapper in the last scoped case set the server process directory to `src/`
while retaining the launcher's effective configuration. The location API
confirmed that the nested processes ran with a `src/` location and resolved
the publisher checkout as the project root.

| Server start | Effective location | Pinned Superpowers and gz-skills | `gzl-update` |
| --- | --- | --- | --- |
| Plain start from `src/` | `src/` | Both loaded | Absent |
| Scoped launcher called from `src/` | Checkout root | Both loaded | Present |
| Scoped configuration with server process started in `src/` | `src/` | Both loaded | Present |
| Plain start in an unrelated directory | Unrelated directory | Both absent | Absent |

The positive controls exposed `using-superpowers` and `GovZero Update
Dependencies`. Both commands were absent outside the project. The plugin
inventory reported Superpowers `522986dabe61efd8bee711a6ffe30df679cf6195`
and gz-skills `d61f9805e63b261508f5507802e07bb3b18d658b` in all three
positive cases. Backplane was absent throughout. The normal user and tracked
project OpenCode configuration matched their original bytes. The disposable
checkout stayed clean.

These checks cover discovery and isolation under the tested temporary
profiles. The supported project command uses the
[scoped launcher](../adoption.md#opencode).

## December 19 invocation check

OpenCode 2.5.1 on macOS 26.6.2 ARM64 loaded the exact GZ Lite 0.27.0
`gzl-update` skill into a model request. The OpenCode release archive matched
GitHub's published SHA-256 digest. The disposable publisher checkout was
`2ef1f05959e3151f7aa0cfbeffd524792dfd9132`, with locked uv 0.13.9 execution
on managed CPython 3.14.11. The invented adopter selected the published
`v0.27.0` at `6d6b8bedf0e09e62d25f59578e495f25b7ba2727`, with the same
Superpowers and gz-skills selections listed above. The skill file matched the
tagged file byte for byte. [OpenCode release](https://github.com/anomalyco/opencode/releases/tag/v2.5.1) · [GZ Lite release](https://github.com/tvproductions/gzlite/releases/tag/v0.27.0)

The scoped launcher ran the session in the invented adopter. A loopback
OpenAI-compatible fixture issued the native `skill` call with ID
`gzl-update` and inspected the next model request. The request included the
full Markdown body from the tagged skill in the tool response. In a plain
OpenCode session outside the adopter, the same call failed and no skill body
reached the request. Both CLI processes exited successfully. The separate
read-only `gzlite freshen` preview returned `current` with no writes or
deletions. The adopter files and the temporary and normal user and project
OpenCode settings matched their original bytes.
[OpenCode skill loading](https://opencode.ai/docs/skills/#loading)

The fixture verifies delivery to the model request boundary. Model judgment
remains unverified.

## December 19 duplicate-handling check

OpenCode 2.5.1 and 2.6.4 produced the same results on macOS 26.6.2 ARM64.
Both release archives matched their published digests. The disposable
publisher checkout was `1a55968390206d42d82303cb31a2b9384a10481b`, running
with locked uv 0.13.9 and managed CPython 3.14.11. The published starter
baseline was v0.28.1 at `6b7e8b3532b1bf1a282a77cb2e0c748bf6d1d4c5`.
[OpenCode 2.5.1](https://github.com/anomalyco/opencode/releases/tag/v2.5.1) ·
[OpenCode 2.6.4](https://github.com/anomalyco/opencode/releases/tag/v2.6.4) ·
[GZ Lite v0.28.1](https://github.com/tvproductions/gzlite/releases/tag/v0.28.1)

The existing user config had no plugin declarations. The isolated profile
copied its schema and model settings and seeded the package cache from a copy
of the existing cache. The fixture added Superpowers 7.0.2
(`22f0b463e7a5e579904dd6211a520321035526f7`) and gz-skills 0.15.1
(`217ae5eca2817b21c7668093929c9848b5ec60d8`) to that profile only.
The checkout selected Superpowers 7.1.0 and gz-skills 0.16.3 at the exact
revisions listed above. Each case used a private authenticated loopback
server. Provider settings, credentials and session data were excluded.
[OpenCode plugin configuration](https://dev.opencode.ai/docs/plugins)

| Launch | Active plugin sources | `gzl-update` |
| --- | --- | --- |
| Plain from the checkout root | The two inherited pins stayed active. Both repository pins failed with `Duplicate plugin ID`. | Absent |
| Scoped launcher from the root or `src/` | Both repository pins were active exactly once. Both calls resolved the checkout root. | Present once from the starter skill path |
| Plain from an unrelated Git repository | Only the two inherited pins were active. | Absent |

The plugin and skill APIs verified all eight cases. Each exposed one
`using-superpowers` and one dependency-maintenance entry skill. Backplane
was absent throughout. The config API returned the original model selection
in every case. The copied config, normal user config and service settings,
and tracked project config matched their original bytes. The disposable
checkout stayed clean. All five existing launcher regression tests passed.
