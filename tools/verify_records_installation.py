"""Exercise the lite records CLI and transactions from an isolated wheel install."""

import argparse
import hashlib
import os
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

from gzlite.gitenv import clean_git_env

ROOT = Path(__file__).resolve().parents[1]


def run_records_suite(python: Path, directory: Path) -> None:
    """Run the records fixtures outside the publisher checkout."""
    environment = clean_git_env()
    for key in ("PYTHONPATH", "PYTHONHOME", "GIT_CONFIG_COUNT"):
        environment.pop(key, None)
    subprocess.run(
        [
            str(python),
            "-I",
            "-m",
            "unittest",
            "discover",
            "-s",
            str(ROOT / "tests"),
            "-p",
            "test_records*.py",
            "-v",
        ],
        cwd=directory,
        env=environment,
        check=True,
    )


def main() -> None:
    """Install the exact wheel and report its qualification inputs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel", required=True, type=Path)
    wheel = parser.parse_args().wheel.resolve(strict=True)
    commit = subprocess.check_output(
        ["git", "-C", str(ROOT), "rev-parse", "HEAD"],
        text=True,
        encoding="utf-8",
        errors="strict",
        env=clean_git_env(),
    ).strip()
    uv = subprocess.check_output(
        ["uv", "--version"],
        text=True,
        encoding="utf-8",
        errors="strict",
    ).strip()
    print(
        f"Checkout {commit}\nWheel SHA-256 {hashlib.sha256(wheel.read_bytes()).hexdigest()}\n{uv}\nHost {platform.platform()}",
        flush=True,
    )
    with tempfile.TemporaryDirectory(prefix="gzlite-records-wheel-") as temporary:
        directory = Path(temporary).resolve()
        environment = directory / "env"
        subprocess.run(
            ["uv", "venv", "--python", sys.executable, str(environment)], cwd=directory, check=True
        )
        python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        subprocess.run(
            ["uv", "pip", "install", "--offline", "--no-deps", "--python", str(python), str(wheel)],
            cwd=directory,
            check=True,
        )
        subprocess.run([str(python), "--version"], cwd=directory, check=True)
        run_records_suite(python, directory)


if __name__ == "__main__":
    main()
