# GZ Lite verifier requirements baseline proposal

**Draft for GZ Lite maintainer approval.** The proposed baseline contains
`GZL-REQ-VERIFIER-ARTIFACTS`, revision 1. GZ Lite owns the requirement and its
identifier. If approved, this baseline can serve as a requirements source for
the [Backplane #46 adoption case](https://github.com/tvproductions/superpowers-backplane/issues/46).
Approval would take effect when given. The original design selection and
delivery retain their December 13, 2026 history.

## GZL-REQ-VERIFIER-ARTIFACTS revision 1

**Title.** Verify adopters with independent test fixtures and archived Markdown.

**Intended users.** Maintainers of GZ Lite Python adopters that verify a checkout
containing independent test projects or Markdown retained from an upstream
repository.

**Requirement.** When an adopter explicitly declares an eligible independent
test fixture or archived Markdown file by its exact checkout-relative path,
`gzlite verify` shall permit fixture-local tool settings in the declared
manifest or skip adopter-checkout validation for relative cross-file links in
the declared archive, as applicable. The verifier shall retain each declared
file and the fixture's source and tests in verification inventory and continue
normal verification checks for the surrounding adopter project.

### Acceptance criteria

1. A valid declaration in `fixture_pyprojects` permits fixture-local tool
   settings in the declared manifest. The verifier accepts both a named
   standalone project and a uv workspace and continues to account for
   fixture source and tests. An undeclared nested manifest remains subject
   to the root tool configuration rule.
2. A valid declaration in `archived_markdown` skips adopter-checkout
   validation for relative cross-file links in the declared archive. The
   verifier continues to validate links to headings within the archive and
   links from active documents to archive headings. A broken link in active
   documentation still fails verification.
3. Invalid, duplicate, missing, and ineligible path declarations fail
   verification. The verifier rejects attempts to declare the package README
   as archived Markdown and continues normal link validation for it.
   Adopters with existing settings can keep them.

**Verification method.** Exercise the public verifier with controlled positive
and negative cases for fixture manifests, archive links, path declarations,
and test accounting. Use installed CLI evidence for the released behavior.
The recorded replay cleared the two diagnostics reported in #30 and then
stopped at a separate archived-document link. That replay supports the two
specific fixes. The full adopter verification result remains open in the
release evidence.

## Origin and delivery evidence

- **Existing work.** [GZ Lite #30](https://github.com/tvproductions/gzlite/issues/30)
  records the adopter's two failures and is closed completed. The maintainer
  confirmed that v0.23.0 shipped both declarations.
  [Issue closeout comment](https://github.com/tvproductions/gzlite/issues/30#issuecomment-7678927916)
- **Original design and selection.** The selected release scope records the
  maintainer's December 13 decision to support both files explicitly. The
  design at the released commit defines the verification behavior.
  [Selected scope](https://github.com/tvproductions/gzlite/blob/30427c5581e51d98cb6811907b911dd8a189d034/ROADMAP.md#selected-0230-scope--verify-adopters-with-fixtures-and-archived-docs) ·
  [Shipped design](https://github.com/tvproductions/gzlite/blob/30427c5581e51d98cb6811907b911dd8a189d034/docs/superpowers/specs/2026-12-13-verifier-fixtures-and-archives-design.md)
- **Delivered behavior.** The implementation and tests landed at
  `cb23ad8fce16260b7015ec45be5698d63b6c1bd2`. Release `v0.23.0` points to
  `30427c5581e51d98cb6811907b911dd8a189d034`, where hosted CI passed. The
  release handoff records the scoped adopter replay and its limits.
  [Implementation and tests](https://github.com/tvproductions/gzlite/commit/cb23ad8fce16260b7015ec45be5698d63b6c1bd2) ·
  [Release](https://github.com/tvproductions/gzlite/releases/tag/v0.23.0) ·
  [Exact-commit CI](https://github.com/tvproductions/gzlite/actions/runs/49153643610) ·
  [Release handoff](https://github.com/tvproductions/gzlite/blob/09d9b98bc11847ad709739e3d749fed09a411828/docs/handoffs/2026-12-13-gzlite-0.23.0-post-release-handoff.md)

## Approval pending

The GZ Lite maintainer reviews the exact identifier, wording, intended users,
and criteria above. Capture the maintainer's actual approval alongside the
exact reviewed revision in a GZ Lite-owned source. Backplane #46 can then
reference that approved source and its approval when it traces the existing
issue to delivery. The historical design and release records supply delivery
context for this proposed baseline.
