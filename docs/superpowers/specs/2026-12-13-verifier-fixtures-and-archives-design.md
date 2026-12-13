# Verify adopters with workspace fixtures and archived Markdown

[Issue #30](https://github.com/tvproductions/gzlite/issues/30) reports two
failures in 0.22.0. An independent workspace fixture is treated as adopter
tool configuration. A copied upstream README is checked against the adopter's
directory layout. The maintainer selected explicit support for these files on
December 13, 2026. Documenting how to rename the fixture and rewrite the links
would work with 0.22.0, at the cost of changing the adopter's data.

Use one optional setting per check in the existing `[tool.gzlite.verify]`
table. `fixture_pyprojects` lists exact checkout-relative paths to nested
`pyproject.toml` files. Each selected manifest must parse and declare a named
project or a uv workspace. Its Ruff, ty, and uv settings belong to the fixture.
Ordinary nested manifests and standalone tool settings remain subject to the
owning root rule. `archived_markdown` lists exact paths to nested Markdown
documents. Treat their cross-file links as upstream references and validate
their fragment-only links locally. Keep their headings available to links
from active documents. The package README must pass normal validation.

Accept forward-slash paths from the actual file inventory. Reject invalid,
duplicate, missing, or ineligible entries. Keep all files in inventory and
retain current executable classification, test discovery, hook, lock and CI
requirements. Report each declared file when using the settings. Existing
adopters can keep their current verifier settings. The legacy table follows
the same behavior during migration.

The issue's exact revision declares a standalone fixture project with
`[tool.ty]`. Its integration test copies it before opening it. Recognizing
only a uv workspace declaration would leave this case blocked.

Run the copied workspace and archive case through the public verifier using
invented data. Verify active link failures, ordinary nested tool configuration
failures, invalid declarations and fixture test accounting. This adds opt-in
behavior for 0.23.0 and keeps the distribution and test obligations of
[ADR-0003 edition 1](../../decisions/ADR-0003-001-own-bootstrap-verification-in-the-starter.md).
