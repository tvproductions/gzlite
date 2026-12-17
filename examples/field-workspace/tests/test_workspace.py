"""Project-owned checks for the worked workspace."""

import ast
import re
import sys
import tomllib
import unittest
from importlib.metadata import distribution
from keyword import iskeyword
from pathlib import Path
from typing import Any

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

ROOT = Path(__file__).resolve().parents[1]
MEMBERS = ["applications/*", "libraries/*"]
EXTERNAL_IMPORTS = {"packaging": "packaging"}
KEBAB_CASE = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")


def read_metadata(project: Path) -> dict[str, Any]:
    with (project / "pyproject.toml").open("rb") as config:
        return tomllib.load(config)


def runtime_imports(source: Path) -> set[str]:
    modules = set()
    for node in ast.walk(ast.parse(source.read_bytes(), filename=str(source))):
        if isinstance(node, ast.Import):
            modules.update(alias.name.partition(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and not node.level and node.module:
            modules.add(node.module.partition(".")[0])
    return modules


class WorkspaceTests(unittest.TestCase):
    def projects(self) -> dict[Path, dict[str, Any]]:
        root_config = read_metadata(ROOT)
        workspace = root_config["tool"]["uv"]["workspace"]
        self.assertEqual(workspace, {"members": MEMBERS})
        projects = {ROOT: root_config}
        for pattern in MEMBERS:
            members = sorted(path for path in ROOT.glob(pattern) if path.is_dir())
            self.assertTrue(members, f"No workspace projects match {pattern}")
            for member in members:
                self.assertFalse(member.is_symlink(), f"Symlinked member {member}")
                projects[member] = read_metadata(member)
        return projects

    def test_layout(self) -> None:
        projects = self.projects()
        names = [config["project"]["name"] for config in projects.values()]
        self.assertEqual(
            len(names), len(set(map(canonicalize_name, names))), "Duplicate distributions"
        )
        for path, config in projects.items():
            with self.subTest(project=path.relative_to(ROOT)):
                project = config["project"]
                name = project["name"]
                self.assertTrue(KEBAB_CASE.fullmatch(name), f"Invalid distribution name: {name}")
                self.assertEqual(path.name, name)
                module = name.replace("-", "_")
                self.assertTrue(module.isidentifier() and not iskeyword(module), module)
                package = path / "src" / module
                self.assertTrue(
                    (package / "__init__.py").is_file(), f"Missing installed layout: {package}"
                )
                self.assertEqual(config["build-system"]["build-backend"], "uv_build")
                for filename in ("ruff.toml", ".ruff.toml", "ty.toml"):
                    self.assertFalse(
                        (path / filename).exists(),
                        f"Competing tool configuration: {path / filename}",
                    )
                if path != ROOT:
                    self.assertTrue({"ruff", "ty"}.isdisjoint(config.get("tool", {})))
                    is_application = path.parent.name == "applications"
                    self.assertEqual(bool(project.get("scripts")), is_application)
                    if not is_application:
                        self.assertTrue((package / "py.typed").is_file())

    def test_direct_runtime_declarations(self) -> None:
        projects = self.projects()
        names = {path: config["project"]["name"] for path, config in projects.items()}
        owners = {name.replace("-", "_"): name for name in names.values()}
        self.assertTrue(owners.keys().isdisjoint(EXTERNAL_IMPORTS))
        owners.update(EXTERNAL_IMPORTS)
        for name in owners.values():
            self.assertEqual(
                canonicalize_name(distribution(name).metadata["Name"]), canonicalize_name(name)
            )

        for path, config in projects.items():
            own_module = names[path].replace("-", "_")
            requirements = map(Requirement, config["project"].get("dependencies", []))
            declared = {
                canonicalize_name(requirement.name)
                for requirement in requirements
                if requirement.marker is None or requirement.marker.evaluate()
            }
            source_files = sorted((path / "src").rglob("*.py"))
            self.assertTrue(source_files, f"No Python source in {path / 'src'}")
            for source in source_files:
                modules = runtime_imports(source) - sys.stdlib_module_names - {own_module}
                for module in sorted(modules):
                    with self.subTest(source=source.relative_to(ROOT), module=module):
                        owner = owners.get(module)
                        self.assertIsNotNone(owner, f"No distribution mapping for {module}")
                        if owner is not None:
                            self.assertIn(
                                canonicalize_name(owner),
                                declared,
                                f"Declare {owner} in {path.relative_to(ROOT)}/pyproject.toml [project.dependencies]",
                            )
