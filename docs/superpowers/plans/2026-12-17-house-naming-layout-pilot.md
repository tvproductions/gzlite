# House naming and layout pilot implementation plan

> **For agentic workers:** Use superpowers:executing-plans to implement this plan task by task.

**Goal** Build and qualify a worked migration with one CLI application and one typed library.

**Architecture** Keep the example at `examples/field-workspace` as an independent uv workspace. Its own unittest hook checks layout and direct runtime declarations using member metadata and Python ASTs. The publisher does not install the example as a dependency.

**Tech stack** Managed CPython 3.14.11, uv/uv_build 0.13.17 for reproduction, Ruff 0.17.7, ty 1.4.0, pre-commit 4.7.0, deptry 0.25.1, and unittest.

**Spec** [Approved pilot design](../specs/2026-12-17-house-naming-layout-pilot-design.md).

## Global constraints

Preserve public behavior, keep the four routine checks, isolate configuration at the example root, use invented data, and leave the published 0.26.0 version mirrors in place. The qualification covers a macOS workspace and stays outside adopter release acceptance.

## Review focus

- An installed external or sibling package remains importable when the project omits its direct declaration.
- Optional and dev dependency groups cannot authorize imports from runtime source, including imports under `TYPE_CHECKING`.
- Invalid or empty member discovery, duplicate names, syntax errors, and absent import mappings fail with actionable diagnostics.
- Invocation from a member still reaches the root Ruff and ty rules.
- Editable imports cannot satisfy artifact verification.

## Tasks

- [x] Create `examples/field-workspace/tests/test_workspace.py` with a unittest gate and confirm the missing fixture fails. Add the packaged root, `applications/field-report`, `libraries/field-units`, root tooling configuration, and the locked environment. Verify the passing fixture and deliberate failures from the hook entry points.
- [x] Reconstruct the brownfield layout in a disposable copy using the same public source and explicit legacy paths. Verify the command and imports before and after. Build each distribution with `uv build --no-sources`, install the wheels in a clean environment outside both workspaces, and inspect distribution metadata and the installed typing marker.
- [x] Record reproduction commands and results in `examples/field-workspace/README.md` and link it from the worked migrations and roadmap. Review the example, design, plan, and documentation together. Run the normal publisher hooks when committing this work and count the observed example hooks against the example scope.
