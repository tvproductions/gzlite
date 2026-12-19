# Worked house naming and layout migration

This invented Python workspace moves two existing distributions into role
folders. The application keeps its `field-report` command and `field_report`
import. The library keeps its `field_units` import and typed `total` function.
The packaged workspace root is `field-workspace`.

| Distribution | Before | After |
| --- | --- | --- |
| `field-report` | `field_report/` | `applications/field-report/` |
| `field-units` | `field_units/` | `libraries/field-units/` |

The members keep their direct runtime declarations and `src/` packages. The
root `pyproject.toml` owns the shared lock, workspace source, Ruff selection,
and ty policy. The example’s unittest hook checks layout and per-project
runtime imports. Use the project’s own explicit import mappings when adapting
that test. The example covers ordinary packages using uv_build’s default
module naming, with one distribution owner per import mapping. It walks
static imports, including `TYPE_CHECKING` branches. Dynamic imports require their own
inventory and reached-path checks. [House naming and layout policy](../../docs/engineering/naming-and-layout.md)

## Reproduce the migration

From this example’s directory, copy it into a disposable Git checkout. Use
managed CPython 3.14.11 and uv 0.14.0 with the current lock. The qualification
history below records the earlier tool selections.

```sh
work=$(mktemp -d)
mkdir "$work/field-workspace"
tar -c --exclude=.venv --exclude=__pycache__ --exclude=.ruff_cache -f - . |
  tar -x -f - -C "$work/field-workspace"
cd "$work/field-workspace"
git init
git add .
uv lock --check
uv sync --locked --all-packages --all-groups
uv run --locked pre-commit install
uv run --locked pre-commit run --all-files
uv run --locked field-report
```

The hook runs the workspace contract checks when source, tests or configuration
change. To verify the full suite for integration, run
`uv run --locked unittest-parallel -s tests --buffer` once and check the test
count and result. That run includes the workspace contract checks. When both
are pending, count the full result as evidence for those tests.

To replay the before state, make a second copy named `field-workspace` under
a separate temporary parent. Move the application and library to the `Before`
paths above. Set `[tool.uv.workspace]` `members` to `["field_report",
"field_units"]`, remove `"N"` from the root Ruff selection, and move the copied
`uv.lock` aside before regenerating it. Run `uv lock`,
`uv sync --locked --all-packages --all-groups`, and `uv run --locked field-report`.
Check that the two imports resolve from the old member directories. Verify
that the CLI output matches `field-report: 5` and `field_units.total((2, 3))`
returns `5` in both layouts.

## Exercise the enforcement

From the migrated workspace and from both member directories, run `uv run
--locked ruff check .` and `uv run --locked ty check .`. Introduce a disposable
`BadModule.py` in each member package with a `BadFunction` declared to return
`int` and returning a string. Ruff should exit 1 with `N999` and `N802`. ty
should exit 1 with `invalid-explicit-return`. Remove both files after the check.

Run the layout and declaration probes independently, restoring the original
files after each probe. First sync the unmodified fixture with all workspace
packages. For these deliberate manifest and path changes only, set
`UV_NO_SYNC=true` when executing `uv run --locked pre-commit run unittest
--all-files`. This keeps the same installed distributions so an import that
still succeeds cannot hide a failing declaration. Use the unmodified lock and
normal sync when running the passing hooks.

| Change in the disposable workspace | Expected unittest failure |
| --- | --- |
| Move `applications/field-report` to `applications/field_report` | Folder and distribution names differ |
| Remove `field-units` from application runtime dependencies | `Declare field-units` |
| Remove `packaging` from application runtime dependencies | `Declare packaging` |
| Move `packaging` to application optional dependencies and replace its runtime import with a `TYPE_CHECKING` import | `Declare packaging`, even with the package in the root dev group |
| Import `missing_mapping` from application source | `No distribution mapping for missing_mapping` |
| Give an application source file invalid Python syntax | `SyntaxError` |
| Move the only library outside its role folder | `No workspace projects match libraries/*` |
| Temporarily rename the root distribution to `FIELD_UNITS` | `Duplicate distributions` |

For the duplicate-name probe, run `.venv/bin/python -m unittest_parallel -s
tests -v` directly so uv’s own metadata validation cannot intercept the
deliberate collision. The other probes exercise the unittest hook.

Run deptry separately at the root. Give it each package’s own source and
metadata, plus the external distribution-to-module mapping as needed.

```sh
uv run --locked --group hygiene deptry src --config pyproject.toml
uv run --locked --group hygiene deptry applications/field-report/src \
  --config applications/field-report/pyproject.toml \
  --package-module-name-map field-units=field_units
uv run --locked --group hygiene deptry libraries/field-units/src \
  --config libraries/field-units/pyproject.toml
```

## Check the built artifacts

Run from the migrated workspace. `work` is the temporary parent created above.

```sh
for package in field-workspace field-report field-units; do
  uv build --no-sources --package "$package" --out-dir "$work/artifacts" || exit
done
mkdir "$work/installed"
uv venv --managed-python --python 3.14.11 "$work/installed/.venv"
uv pip install --python "$work/installed/.venv/bin/python" "$work"/artifacts/*.whl
cd "$work/installed"
env -u PYTHONPATH .venv/bin/field-report
env -u PYTHONPATH uv run --no-project --python .venv/bin/python python - <<'PY'
import sys
from importlib.metadata import distribution, requires
from pathlib import Path

import field_report
import field_units
import field_workspace

for module in (field_report, field_units, field_workspace):
    assert Path(module.__file__).is_relative_to(sys.prefix)
assert field_units.total((2, 3)) == 5
assert distribution("field-units").locate_file("field_units/py.typed").is_file()
assert set(requires("field-report")) == {"field-units==0.1.0", "packaging==26.4"}
PY
```

## Observed qualification

On December 17, 2026, macOS ARM64 with Astral CPython 3.14.11, uv and uv_build
0.13.17, Ruff 0.17.7, ty 1.4.0, pre-commit 4.7.0 and deptry 0.25.1 passed all
four example hooks and the three deptry checks. The deliberate violations
above each exited 1. The restored example passed. All three distributions
built from their sdists. The clean wheel installation resolved all three
imports from its own `site-packages`, preserved the before CLI output,
included `py.typed`, and declared both direct application dependencies.

The scope is a local pure-Python workspace pilot. CI on other platforms,
embedded Python, native skill discovery, Backplane, and strict adopter
acceptance remain unverified here. The publisher’s locked `gz-mindload` 0.1.1
passed its qualification checks and measured the seven pilot functions at a
maximum of 13 against ceiling 15. This example did not change the separate
publisher source scope, which reported 60 violations at the 0.26.0 preflight.
Reproduce from the GZ Lite repository root with a fresh output path.

```sh
report_dir=$(mktemp -d)
uv run --locked --group hygiene python -m tools.engineering.cognitive_check \
  --engine gz_mindload:score_cognitive --root examples/field-workspace \
  --paths src applications libraries tests --output "$report_dir/cognitive.json"
```

[Publisher 0.26.0 preflight](../../docs/evidence/2026-12-16-0.26.0-release.md#december-17-release-analysis) ·
[Pilot design and rule coverage](../../docs/superpowers/specs/2026-12-17-house-naming-layout-pilot-design.md)
