# Muse workspace qualification — December 20, 2026

The disposable fixture used Muse Code 1.4.28 (1.4.28-R10562.1) on macOS ARM64,
separate HOME and XDG directories, and the offline echo provider. The
[approved workspace boundary](../decisions/ADR-0012-001-provision-additional-harnesses-at-repository-scope.md)
applies. The test exercised the existing workspace interface.

- Four echo runs completed in trusted root, trusted nested, untrusted root,
  and unrelated Git workspaces. The trusted root request contained the root
  sentinel. The trusted nested request contained root and nested sentinels and
  omitted the same-directory CLAUDE.md sentinel. The outside and untrusted
  requests contained neither project sentinel.
- Trusted root discovery reported one valid flat skill and identified the
  second package's missing description. A skill inside a nested collection
  was absent. The untrusted root inventory reported skipped project skills.
  The nested directory supplied as the workspace had no project skills.
  Pass the repository root explicitly to inspect its inventory from there.
- Exact local checkouts at Superpowers
  `522986dabe61efd8bee711a6ffe30df679cf6195` and gz-skills
  `d61f9805e63b261508f5507802e07bb3b18d658b` exposed 36 unique skills via
  per-skill links in the trusted root. Both clones were clean, with their
  canonical Git origins and full SHAs verified before linking.
- For the mixed-host control, an isolated Codex 0.179.0 profile loaded the
  publisher's tracked and installed 0.20.0 catalog. Root and nested Codex
  inspections found 79 entries, including 36 duplicate names. The duplicate
  entry paths came from both the native Superpowers 7.0.2 and gz-skills
  0.15.1 pins and Muse's shared workspace links to 7.1.0 and 0.16.3. The
  outside control found six unrelated built-in skills and neither entry path.
  The shared-link setup fails mixed-host pin isolation when the revisions differ.
- Muse accepted the starter plugin directory and reported four warnings,
  including multiple manifests and three unsupported fields. This check
  establishes validator behavior. Project-mode native installation,
  lifecycle, and model-driven skill execution still need their own evidence.

The flat project skill and instruction path is verified within the echo
fixture's scope. Keep optional workflow links out of mixed workspaces until
the effective source in each host is verified.
