# Roadmap

GZ Lite is working toward adoption that maintainers can independently verify
across supported environments. Review priorities at milestone boundaries
and check the forward view at release selection and publication.
[Issue tracker](https://github.com/tvproductions/gzlite/issues) ·
[Published changes](CHANGELOG.md)

[GZ Go Lite](https://github.com/tvproductions/gzglite) owns its
[Go qualification](https://github.com/tvproductions/gzlite/issues/21) and
release schedule. [Compare shared behavior](docs/prd-1.0.0.md#how-python-and-go-relate)
when it changes. Python releases proceed independently.

<a id="next-work-in-recommended-order"></a>

## Next

Continue the [Python 1.0 requirements](docs/prd-1.0.0.md) from the
[R1–R4 acceptance results](docs/requirements/python-r1-r4.md). On resume,
check current deferrals even if an older handoff lists the work as next.
The maintainer selects release scope separately. The
[additional product proposals](docs/prd-1.0.0.md#proposed-requirements-for-review)
are open for review. The table below covers work already under evaluation.

| Requirement | What to verify |
| --- | --- |
| [R1](docs/prd-1.0.0.md#r1-plan-from-product-requirements) | Follow a proposed change to its actual outcome. Reject copied IDs and keep deferred work out of a resumed selection. |
| [R2](docs/prd-1.0.0.md#r2-establish-the-same-python-baseline-in-new-and-existing-projects) | Compare new and migrated Python projects in both lanes. Flag any passing substitute that bypasses unittest. |
| [R3](docs/prd-1.0.0.md#r3-keep-project-tooling-scoped-and-updatable) | Identify the hosts with evidence for the selected revision before and after an upgrade and rollback. |
| [R4](docs/prd-1.0.0.md#r4-ship-a-bounded-increment-and-preserve-its-history) | Trace what actually shipped and verify the upgrade from 0.32.0. |

### Close remaining native/platform proof gaps

**R3.1–R3.2.** The [Windows Codex check](docs/requirements/2026-12-28-adopter-documentation-and-verification.md#host-evidence-and-limits)
covered discovery with the 0.31.1 catalog. Verify invocation on the selected
revision at the root and in a nested directory, check an outside project and
compare user settings after recovery. Record each host separately, including
Claude project discovery and OpenCode nested invocation. Embedded XPPython3
still needs a consuming plugin and a simulator run beyond startup.
[Native discovery](docs/structure.md#native-development-skills) ·
[Platform evidence](docs/evidence/2026-12-17-native-platform-discovery.md) ·
[Claude Code](docs/evidence/2026-12-17-claude-code-project-discovery.md) ·
[OpenCode nested server](docs/evidence/2026-12-17-opencode-nested-discovery.md)

### Lite management records and follow-through

**R4.1 and R4.3.** Trace the selected work through a merge, a squash and a
revert to the tagged product. Confirm that a copied work ID cannot establish
delivery. Keep the project's existing records authoritative.

## After 1.0

### Make adoption acceptance independently inspectable

Maintainers can inspect lane selection, managed configuration, Python
conformance, native discovery, and release eligibility in one read-only
report backed by their existing records and profile schema. Accept the design
when a fixture distinguishes missing, failed, stale and inapplicable evidence,
an absent lane, and open departures with an owner and a revisit condition.
Review the report and its case against the next governing PRD after 1.0 ships.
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

## Later

- After Backplane qualification and explicit adoption, verify transfer of
  Lite records to Heavy before switching authority. Preserve identities,
  relationships, criteria, history and open work.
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
