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
profiles. Model invocation and duplicate handling with an existing user
profile remain open. The supported project command continues to use the
[scoped launcher](../adoption.md#opencode).
