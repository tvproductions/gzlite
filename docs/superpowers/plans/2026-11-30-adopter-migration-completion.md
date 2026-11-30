# Adopter Migration Completion Implementation Plan

> **For agentic workers:** Use `superpowers:executing-plans` to execute the approved work on `main`.

**Goal** — Configure new projects and reconcile prior adopters to the GZ Lite name.

**Architecture** — Keep declarative fragment paths in the starter and recorded
history. Share rename planning between the two existing transactional commands.
Keep verification compatibility at its existing configuration readers.

**Spec** — [Approved scope](../specs/2026-11-30-adopter-migration-completion-design.md).

## Constraints

Use exact `AGENTS-gzlite.MD`, immutable release pins, Python 3.14, locked uv and
unittest. Keep the current component selection for this scoped change. Preserve
project instructions, unrelated files, activation scope and the history of what
published releases actually wrote. The release is a local candidate.

## Tasks

- [x] Add red tests for configure output, migrated and freshened pointers and
  edited fragment recovery, differing destinations, and canonical verifier input.
- [x] Bind the new fragment in current resources and history extraction. Add the
  rename to the existing plan, fingerprint, backup and rollback path. Keep old
  releases readable. Check generated and project-authored pointer cases.
- [x] Accept canonical verifier hook, workflow and settings alongside historical
  inputs. Update live adoption documentation and packaged guidance.
- [x] Set 0.15.0 in source metadata, catalogs, generated resources and the lock.
  Preserve exact development-host bindings until a catalog is published.
- Verify the installed wheel with invented greenfield, legacy and existing
  GZ Lite adopters. Rerun the four hooks, validate catalogs and check the diff.
