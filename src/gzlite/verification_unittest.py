"""Run and account for the adopter's unittest suite in its locked uv environment."""

from __future__ import annotations

import ast
import fnmatch
import json
import subprocess
import sys
import tempfile
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, cast

type OwnedSuite = tuple[unittest.TestSuite, tuple[unittest.TestCase, ...]]


@dataclass(frozen=True)
class DiscoverySelection:
    """One standard unittest discovery selection."""

    start: str = "tests"
    pattern: str = "test*.py"
    top_level: str | None = None


@dataclass(frozen=True)
class AdditionalSuite:
    """An independently owned suite and its locked dependency groups."""

    selection: DiscoverySelection
    directory: Path
    groups: tuple[str, ...]


def _directory(root: Path, raw: str, label: str) -> Path:
    relative = Path(raw)
    destination = (root / relative).resolve()
    if (
        not raw
        or relative.is_absolute()
        or relative.drive
        or " " in raw
        or not destination.is_relative_to(root)
        or destination.relative_to(root).parts[:1] in {(".git",), (".venv",)}
    ):
        raise ValueError(f"unittest {label} must be a project-local directory")
    return destination


def discovery_selection(root: Path, data: dict[str, Any]) -> DiscoverySelection:
    """Validate configuration in both bootstrap and implementation checkouts."""
    if set(data) - {"start", "pattern", "top_level"} or any(
        not isinstance(value, str) for value in data.values()
    ):
        raise ValueError("unittest selection supports only string start, pattern and top_level")
    selection = DiscoverySelection(**data)
    start = _directory(root, selection.start, "start")
    if selection.top_level is not None:
        top = _directory(root, selection.top_level, "top_level")
        if not start.is_relative_to(top):
            raise ValueError("unittest start must be inside top_level")
    if not selection.pattern or any(sep in selection.pattern for sep in ("/", "\\")):
        raise ValueError("unittest pattern must be a filename glob")
    return selection


def _additional_selection(
    root: Path, entry: object, dependency_groups: dict[str, Any]
) -> tuple[DiscoverySelection, tuple[str, ...]]:
    label = "additional_suites"
    if not isinstance(entry, dict) or "start" not in entry:
        raise ValueError(f"{label}: each suite needs an explicit start directory")
    options = cast("dict[str, Any]", entry.copy())
    groups = options.pop("groups", [])
    if not isinstance(groups, list) or any(
        not isinstance(group, str) or group not in dependency_groups for group in groups
    ):
        raise ValueError(f"{label}: groups must name declared dependency groups")
    if len(groups) != len(set(groups)):
        raise ValueError(f"{label}: duplicate dependency group")
    try:
        selection = discovery_selection(root, options)
    except ValueError as error:
        raise ValueError(f"{label}: {error}") from error
    return selection, tuple(cast("list[str]", groups))


def additional_suites(
    root: Path, primary: DiscoverySelection, data: object, dependency_groups: dict[str, Any]
) -> tuple[AdditionalSuite, ...]:
    """Validate ownership of additional suites without narrowing the primary suite."""
    label = "additional_suites"
    if not isinstance(data, list):
        raise ValueError(f"{label}: expected an array of unittest selections")
    directories = [_directory(root, primary.start, "start")]
    suites = []
    for entry in data:
        selection, group_names = _additional_selection(root, entry, dependency_groups)
        directory = (root / selection.start).resolve()
        if any(
            directory.is_relative_to(other) or other.is_relative_to(directory)
            for other in directories
        ):
            raise ValueError(f"{label}: overlapping unittest start directory {selection.start}")
        if not directory.is_dir():
            raise ValueError(f"{label}: missing unittest start directory {selection.start}")
        directories.append(directory)
        suites.append(AdditionalSuite(selection, directory.relative_to(root), group_names))
    return tuple(suites)


def _suite_cases(suite):
    if isinstance(suite, unittest.TestCase):
        yield suite
    else:
        for item in suite:
            yield from _suite_cases(item)


def _owner(test: unittest.TestCase) -> Path | None:
    module = sys.modules.get(type(test).__module__)
    source = getattr(module, "__file__", None)
    return Path(source).resolve() if source else None


class OwningLoader(unittest.TestLoader):
    """Record local package aggregators reached by discovery."""

    def __init__(self):
        super().__init__()
        self.aggregates: dict[Path, tuple[Path | None, ...]] = {}

    def loadTestsFromModule(self, module, *, pattern=None):
        suite = super().loadTestsFromModule(module, pattern=pattern)
        source = getattr(module, "__file__", None)
        if source and Path(source).name == "__init__.py" and hasattr(module, "load_tests"):
            self.aggregates[Path(source).resolve()] = tuple(
                _owner(case) for case in _suite_cases(suite)
            )
        return suite


class OwningResult(unittest.TextTestResult):
    """Count confirmed successes rather than inferring success from test counts."""

    def __init__(self, stream, descriptions, verbosity):
        super().__init__(stream, descriptions, verbosity)
        self.successes: list[unittest.TestCase] = []
        self.started: list[unittest.TestCase] = []

    def startTest(self, test):
        super().startTest(test)
        self.started.append(test)

    def addSuccess(self, test):
        super().addSuccess(test)
        self.successes.append(test)


def _test_class_names(tree: ast.Module) -> set[str]:
    classes = set()
    supported = {"TestCase", "IsolatedAsyncioTestCase"}
    modules = set()
    for node in tree.body:
        if isinstance(node, ast.Import):
            modules.update(
                alias.asname or alias.name for alias in node.names if alias.name == "unittest"
            )
        elif isinstance(node, ast.ImportFrom) and node.module in {"unittest", "unittest.case"}:
            classes.update(
                alias.asname or alias.name for alias in node.names if alias.name in supported
            )
    classes.update(f"{module}.{name}" for module in modules for name in supported)
    return classes


def _declares_test(tree: ast.Module) -> bool:
    classes = _test_class_names(tree)
    for node in tree.body:
        if not isinstance(node, ast.ClassDef) or not any(
            ast.unparse(base) in classes for base in node.bases
        ):
            continue
        classes.add(node.name)
        if any(
            isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef))
            and method.name.startswith("test")
            for method in node.body
        ):
            return True
    return False


def _binds_load_tests(node: ast.stmt) -> bool:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return node.name == "load_tests"
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return any((alias.asname or alias.name) == "load_tests" for alias in node.names)
    targets: list[ast.expr] = []
    if isinstance(node, ast.Assign):
        targets = node.targets
    elif isinstance(node, ast.AnnAssign):
        targets = [node.target]
    return any(
        isinstance(part, ast.Name) and part.id == "load_tests" and isinstance(part.ctx, ast.Store)
        for target in targets
        for part in ast.walk(target)
    )


def _declarations(root: Path, path: Path) -> tuple[bool, bool]:
    try:
        tree = ast.parse((root / path).read_bytes(), filename=path.as_posix())
    except SyntaxError, UnicodeError, ValueError:
        # Keep this module visible. Discovery supplies the actual import error.
        return True, False
    return _declares_test(tree), any(_binds_load_tests(node) for node in tree.body)


def _test_candidates(
    root: Path, selection: DiscoverySelection, python_paths: set[Path]
) -> tuple[set[Path], set[Path]]:
    start = _directory(root, selection.start, "start").relative_to(root)
    patterns = ("test*.py", "*_test.py", selection.pattern)
    candidates = set()
    aggregators = set()
    for path in sorted(python_paths):
        conventional = any(fnmatch.fnmatchcase(path.name, pattern) for pattern in patterns)
        test, hook = (False, False)
        if path.is_relative_to(start) or path.is_relative_to("tests"):
            test, hook = _declarations(root, path)
        if conventional or test or hook:
            candidates.add(root / path)
        if hook and not test and path.name == "__init__.py":
            aggregators.add(root / path)
    return candidates, aggregators


def _missing_tests(
    root: Path,
    loader: OwningLoader,
    collected: tuple[unittest.TestCase, ...],
    candidates: set[Path],
    aggregators: set[Path],
    python_paths: set[Path],
) -> set[Path]:
    owners = {_owner(case) for case in collected}
    if any(owner is None or not owner.is_relative_to(root) for owner in owners):
        raise ValueError("unittest suite contains tests from outside the checkout")
    if any(owner is not None and owner.relative_to(root) not in python_paths for owner in owners):
        raise ValueError("unittest suite contains tests outside the inventoried adopter modules")
    accounted = set(owners)
    for path in aggregators:
        owned_children = loader.aggregates.get(path, ())
        if owned_children and all(
            owner is not None
            and owner in owners
            and owner.is_relative_to(path.parent)
            and owner != path
            for owner in owned_children
        ):
            accounted.add(path)
    return candidates - accounted


def run_adopter_tests(
    root: Path,
    selection: DiscoverySelection,
    paths: tuple[Path, ...],
    suites: tuple[AdditionalSuite, ...],
    *,
    parallel: bool = False,
    changed: tuple[Path, ...] | None = None,
) -> int:
    """Run and account for each suite without assigning any file to two owners."""
    primary = {path for path in paths if path.suffix == ".py"}
    additional = []
    for suite in suites:
        owned = {path for path in primary if path.is_relative_to(suite.directory)}
        primary.difference_update(owned)
        additional.append((suite, owned))
    if suites:
        print(f"unittest suite: {selection.start}", flush=True)
    failed = _run_locked_suite(root, selection, primary, parallel=parallel, changed=changed) != 0
    for suite, owned in additional:
        print(f"unittest suite: {suite.selection.start}", flush=True)
        if _run_locked_suite(
            root, suite.selection, owned, suite.groups, parallel=parallel, changed=changed
        ):
            failed = True
    return int(failed)


def _run_locked_suite(
    root: Path,
    selection: DiscoverySelection,
    paths: set[Path],
    groups: tuple[str, ...] = (),
    *,
    parallel: bool,
    changed: tuple[Path, ...] | None,
) -> int:
    """Launch the discovery process with the target project's actual locked Python."""
    request = {
        "selection": {key: value for key, value in asdict(selection).items() if value is not None},
        "paths": sorted(path.as_posix() for path in paths),
        "changed": None if changed is None else [path.as_posix() for path in changed],
    }
    # A same-size edit at the cached timestamp can otherwise execute stale tests.
    with tempfile.TemporaryDirectory(prefix="gz-verifier-bytecode-") as cache:
        command = [
            "uv",
            "run",
            "--locked",
            "--project",
            str(root),
            "--managed-python",
            *(f"--group={group}" for group in groups),
            "python",
            "-I",
            "-B",
            "-X",
            f"pycache_prefix={cache}",
        ]
        if parallel:
            from gzlite.verification_parallel import run_parallel

            return run_parallel(root, command, request, Path(cache))
        result = subprocess.run(
            [*command, str(Path(__file__).resolve())],
            cwd=root,
            input=json.dumps(request).encode("utf-8"),
            check=False,
        )
    return 0 if result.returncode == 0 else 1


def discover_owned(request: dict[str, Any]) -> OwnedSuite:
    """Discover and audit the suite once in the target's locked environment."""
    root = Path.cwd().resolve()
    selection = discovery_selection(root, request["selection"])
    pin = (root / ".python-version").read_text(encoding="utf-8").strip()
    actual = ".".join(map(str, sys.version_info[:3]))
    if sys.implementation.name != "cpython" or actual != pin:
        raise ValueError(f"test interpreter {actual} does not match the project pin {pin}")
    paths = {Path(path) for path in request["paths"]}
    start = _directory(root, selection.start, "start")
    if not start.is_dir():
        raise ValueError(
            f"adopter tests are required: missing unittest start directory {selection.start}"
        )
    top = _directory(root, selection.top_level, "top_level") if selection.top_level else None
    candidates, aggregators = _test_candidates(root, selection, paths)
    sys.path.insert(0, str(root))
    loader = OwningLoader()
    suite = loader.discover(str(start), selection.pattern, str(top) if top else None)
    if loader.errors:
        for error in loader.errors:
            print(error, file=sys.stderr)
        raise ValueError("unittest discovery failed")
    collected = tuple(_suite_cases(suite))
    missing = _missing_tests(root, loader, collected, candidates, aggregators, paths)
    if missing:
        names = ", ".join(path.relative_to(root).as_posix() for path in sorted(missing))
        raise ValueError(f"unittest discovery did not collect owned cases from: {names}")
    if not collected:
        raise ValueError("no successful adopter test was recorded")
    return suite, collected


def module_suites(discovered: OwnedSuite) -> list[OwnedSuite]:
    """Keep module fixtures together and preserve custom suite execution."""
    suite, collected = discovered
    pending = [suite]
    while pending:
        group = pending.pop()
        if type(group) is not unittest.TestSuite:
            return [discovered]
        pending.extend(item for item in group if not isinstance(item, unittest.TestCase))
    modules: dict[str, list[unittest.TestCase]] = {}
    for case in collected:
        modules.setdefault(type(case).__module__, []).append(case)
    return [(unittest.TestSuite(cases), tuple(cases)) for cases in modules.values()]


def _changed_test_paths(changed: list[str]) -> tuple[set[Path], set[str]]:
    paths = {Path(path) for path in changed}
    if any(path.is_absolute() or path.drive or ".." in path.parts for path in paths):
        raise ValueError("verification paths must be checkout-relative")
    test_names = {
        name
        for path in paths
        if path.suffix == ".py"
        for name in (f"test_{path.stem}", f"{path.stem}_test")
    }
    return paths, test_names


def _focused_suite(discovered: OwnedSuite, changed: list[str]) -> OwnedSuite:
    root = Path.cwd().resolve()
    paths, test_names = _changed_test_paths(changed)
    groups = module_suites(discovered)
    affected: list[OwnedSuite] = []
    smoke: list[OwnedSuite] = []
    for group, cases in groups:
        owners = {owner.relative_to(root) for case in cases if (owner := _owner(case))}
        if owners & paths or any(owner.stem in test_names for owner in owners):
            affected.append((group, cases))
        if any(owner.name == "test_smoke.py" for owner in owners):
            smoke.append((group, cases))
    selected = affected or smoke or [min(groups, key=lambda group: len(group[1]))]
    return (
        unittest.TestSuite(group for group, _ in selected),
        tuple(case for _, cases in selected for case in cases),
    )


def count_owned_successes(collected: tuple[unittest.TestCase, ...], result: OwningResult) -> int:
    """Preserve the identity of tests actually executed by the selected suite."""
    identities = {id(case) for case in collected}
    if any(id(case) not in identities for case in (*result.started, *result.successes)):
        raise ValueError("unittest suite ran tests outside the collected adopter cases")
    return len(result.successes)


def main() -> int:
    """Run focused or legacy verification in an isolated locked interpreter."""
    try:
        request = json.load(sys.stdin)
        discovered = discover_owned(request)
        if request["changed"] is not None:
            discovered = _focused_suite(discovered, request["changed"])
        suite, collected = discovered
        runner = unittest.TextTestRunner(verbosity=2, resultclass=OwningResult)
        result = cast("OwningResult", runner.run(suite))
        if not result.wasSuccessful():
            return 1
        successes = count_owned_successes(collected, result)
        if not successes:
            raise ValueError("no successful adopter test was recorded")
        print(f"behavior PASS; {successes} successful adopter test(s)")
        return 0
    except (ImportError, OSError, TypeError, ValueError, RecursionError) as error:
        print(f"verification blocked: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
