# Roadmap

<!--
State the project's current direction in a sentence. Replace the invented
entries below with your own outcomes and links. Remove unused sections.
Review this roadmap at your project's regular review and at release selection
and publication. Keep version scope and delivery commitments in the release
plan, execution details in the backlog, and published history in the changelog.
Link each outcome and its work items to the same accepted next-major PRD
criterion. Explain the result that connects them. Keep a deferred outcome
visible on resume until the maintainer changes its priority.
-->

## Now

### Resume interrupted imports

Archive maintainers can resume a stopped import and finish without duplicate
records, so a connection loss does not require reprocessing the entire file.
Accept when an interrupted and resumed import matches an uninterrupted import
record for record. Requires stable source identifiers.
<!-- Example: Import PRD I1 requires identical totals after a restart.
Link the accepted revision, restart check, governing work and release scope. -->

## Next

### Identify rejected rows without rerunning an import

Archive maintainers can send an actionable report back to the data provider.
Shape the report using representative rejected files. Sequence this after
stable source identifiers if reports need to match rows across attempts.
<!-- Link to the validated need and any confirmed dependency. -->

## Later

- Explore scheduled imports for recurring data feeds. Revisit once the
  supported feed formats and operating burden are understood.

## Not now

- Bidirectional synchronization is deferred while imports remain one-way.
  Revisit if archive maintainers need to propagate local edits to a provider.
