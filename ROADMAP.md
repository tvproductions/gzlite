# Roadmap

GZ Lite is working toward adoption that maintainers can independently verify
across supported environments. Review priorities at milestone boundaries
and check the forward view at release selection and publication.
[Issue tracker](https://github.com/tvproductions/gzlite/issues) ·
[Published changes](CHANGELOG.md)

<a id="next-work-in-recommended-order"></a>

## Now

### 0.32.0 — Adopter documentation and settings verification

Adopters in both lanes can check that their command reference matches the
program. Projects without runtime settings can run their tests without adding
a dummy loader. Verify the instructions in both lanes, exercise the documented
comparison and check both settings commands against the
[selected scope](docs/requirements/2026-12-28-adopter-documentation-and-verification.md).

## Next

### Close remaining native/platform proof gaps

Adopters can verify repository-scoped discovery and invocation on supported
CLI hosts and run the required checks in embedded XPPython3. Windows discovery
needs a Windows runner and XPPython3 validation needs a simulator host. Accept
the native claims with exact host and source versions, independent root,
nested and outside checks, and evidence that user settings are preserved.
[Native discovery](docs/structure.md#native-development-skills) ·
[Platform evidence](docs/evidence/2026-12-17-native-platform-discovery.md) ·
[Claude Code](docs/evidence/2026-12-17-claude-code-project-discovery.md) ·
[OpenCode nested server](docs/evidence/2026-12-17-opencode-nested-discovery.md)

### Make adoption acceptance independently inspectable

Maintainers can inspect lane selection, managed configuration, Python
conformance, native discovery, and release eligibility in one read-only
report backed by their existing records and profile schema. Accept the design
when a fixture distinguishes missing, failed, stale and inapplicable evidence,
an absent lane, and open departures with an owner and a revisit condition.
Selecting 1.0.0 requires a new PRD and bounded release scope.
[Strict-adoption design](docs/engineering/strict-adoption-design.md)

#### Design-stage adopter acceptance case

Use an invented project to verify reporting before implementation planning.
For an initial release, require a bounded scope, resolved requirement IDs,
exclusions and measurable acceptance criteria. For a major, require the new
version-specific PRD. Report applicable approved ADRs and exact-edition gaps
for any new architectural decisions. Exercise negative cases for missing
scope, unresolved requirements and a wrong ADR edition, plus a valid control.

The [Parcel Count case and verifier results](docs/engineering/adopter-acceptance-case.md)
show how to distinguish a verified adoption from a release with missing scope.
Replay the combined gaps and trace each finding to its owning record before
planning the report.

### Lite management records and follow-through

- Maintainers can trace recorded work to resulting commits through merges,
  squashes and reverts. Include copied metadata as a negative control.
- Maintainers can transfer lite records to a qualified heavy workflow while
  preserving identities, relationships, criteria, history and open work.
  Switch authority after verifying arrival. This depends on Backplane readiness.

Apply the [design-stage acceptance case](#design-stage-adopter-acceptance-case)
where it applies to each independently scoped deliverable.

## Later

- Qualify [a separate Go tier](https://github.com/tvproductions/gzlite/issues/21)
  under its own runtime and verification baseline.
- Define language, environment and product-specific support beyond the current
  Python baseline.
- Consider adopter-selected product templates and registration for
  project-owned operational plugins.

### Python engineering policy follow-up

Clarify which analysis utilities belong to projects and which can be shared.
Review released idiom and standard-library coverage before choosing workflow
routing. Adopters keep ownership of cohesion and its verification. Assess
build-only dependency scan coverage as the tooling supports it.
[Analysis requirements](docs/engineering/python.md#adoptionrelease-analysis-and-on-demand-hygiene) ·
[Dependabot scope](docs/engineering/dependabot.md)

## Not now

- **Backplane activation.** Revisit after upstream host and adapter acceptance
  and reviewed combined-stack evidence. Adoption remains explicit.
  [Backplane policy](docs/adoption.md#maintaining-the-adopted-stack)
- **Native Muse Code and Antigravity activation.** Revisit upon qualification of
  project-scoped installation or a separately approved scoped launcher.
  [Muse plan](docs/superpowers/plans/2026-12-09-muse-harness.md) ·
  [Antigravity plan](docs/superpowers/plans/2026-12-09-agy-harness.md#tier-2--promotion-and-implementation-boundary)
- **Broader Ruff, ty and naming changes.** Revisit the proposed checks and
  majority-rule quota when evidence supports a bounded rule set. Revisit
  cognitive measurement for standalone Python 3.12 and embedded XPPython3
  when there is a supported route to qualify.
  [Naming proposal](docs/evidence/2026-11-14-naming-layout-proposal.md) ·
  [Cognitive policy](docs/engineering/cognitive-integration.md#completion-still-required)
