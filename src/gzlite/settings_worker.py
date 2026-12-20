"""Run a declared adopter loader in the adopter's locked interpreter."""

import sys
from collections.abc import Callable
from importlib import import_module
from inspect import getsourcefile
from pathlib import Path

from pydantic_settings import BaseSettings


def main() -> int:
    reference, file, report = sys.argv[1:]
    module_name, attribute = reference.split(":")
    root = Path.cwd().resolve()
    sys.path.extend((str(root), str(root / "src")))
    try:
        loader = getattr(import_module(module_name), attribute)
        if not callable(loader) or not _checkout_object(loader, root):
            return 3
        settings = loader(Path(file))
    except Exception, SystemExit:
        # The loader may include sensitive configuration values in its exceptions.
        return 2
    if not isinstance(settings, BaseSettings):
        return 4
    if not _checkout_object(type(settings), root):
        return 6
    try:
        loader(Path(report).parent / "missing" / "settings.json")
    except Exception:
        Path(report).touch()
        return 0
    return 5


def _checkout_object(value: type[object] | Callable[..., object], root: Path) -> bool:
    try:
        filename = getsourcefile(value)
    except TypeError:
        return False
    if filename is None:
        return False
    source = Path(filename).resolve()
    return source.is_relative_to(root) and source.relative_to(root).parts[:1] != (".venv",)


if __name__ == "__main__":
    raise SystemExit(main())
