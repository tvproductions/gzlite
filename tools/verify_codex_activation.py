"""Replay the incident against real Codex in a disposable, explicitly trusted fixture."""

import json
import os
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch

from gzlite.codex_native import _inspect
from gzlite.gitenv import clean_git_env

ROOT = Path(__file__).resolve().parents[1]
OLD = "15937cf8cbb15caa3f7c37c088a4717247d8e066"
NEW = "af6dce53ad1264d25702a94be25083a4b50cf28b"
SKILLS = {
    "gz-skills:gzs-git-sync",
    "gz-skills:gzs-update-dependencies",
    "superpowers:using-superpowers",
    "gzlite:gzl-update",
}


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", *args],
        cwd=root,
        env=clean_git_env(),
        check=True,
        text=True,
        stdout=subprocess.PIPE,
    ).stdout.strip()


def activate(root: Path, *mode: str) -> None:
    command = ["gzlite", "codex-activation", "--project", str(root), *mode]
    review = json.loads(subprocess.check_output(command, cwd=root))
    print(root.name, mode, review["status"], flush=True)
    result = json.loads(
        subprocess.check_output(
            [
                *command,
                "--apply",
                "--prepare-native",
                "codex",
                "--fingerprint",
                review["fingerprint"],
            ],
            cwd=root,
        )
    )
    if result["status"] not in {"verified", "saved", "restored"}:
        raise ValueError(result)


def probe(root: Path, catalog: str) -> None:
    for cwd in (root, root / "src"):
        found = [(n, p) for n, p in _inspect("codex", cwd).skills if n in SKILLS]
        if {n for n, _ in found} != SKILLS or len(found) != len(SKILLS):
            raise ValueError(f"missing or duplicate skills in {cwd}")
        for name, path in sorted(found):
            if not path.is_relative_to(Path(os.environ["CODEX_HOME"]) / "plugins/cache" / catalog):
                raise ValueError(f"unexpected source for {name}")
            print(cwd, name, path, flush=True)


def replay(base: Path) -> None:
    home, origin, direct, managed = (
        base / name for name in ("home", "origin", "direct", "managed")
    )
    home.mkdir()
    origin.mkdir()
    git(origin, "init", "-q", "-b", "main")
    local = Path(".codex/config.toml")
    source = local.with_name("config.source.toml")
    (origin / ".codex").mkdir()
    (origin / local).write_text(git(ROOT, "show", f"{OLD}:{local}") + "\n")
    git(origin, "add", ".")
    git(origin, "commit", "-qm", "tracked binding")
    prior = git(origin, "rev-parse", "HEAD")
    git(base, "clone", "-q", str(origin), str(direct))
    (direct / "src").mkdir()
    profile = home / "config.toml"
    profile.write_text(
        "".join(
            f'[projects.{json.dumps(str(p))}]\ntrust_level="trusted"\n' for p in (direct, managed)
        )
    )
    before = profile.read_bytes()
    outside = _inspect("codex", base)
    git(origin, "mv", str(local), str(source))
    (origin / ".gitignore").write_text(f"/{local}\n")
    git(origin, "add", ".")
    git(origin, "commit", "-qm", "convert")
    git(base, "clone", "-q", str(origin), str(managed))
    (managed / "src").mkdir()
    activate(managed)
    activate(direct, "--save-prior")
    git(direct, "pull", "--ff-only")
    if (direct / local).exists():
        raise ValueError("the first pull did not exercise Git removal")
    activate(direct, "--recover-from", prior)
    (origin / source).write_text(git(ROOT, "show", f"{NEW}:{local}") + "\n")
    git(origin, "commit", "-qam", "select next catalog")
    for project in (direct, managed):
        probe(project, "gzlite-0-18-2")
        original = (project / local).read_bytes()
        if project == direct:
            git(project, "pull", "--ff-only")
        else:
            git(project, "fetch", "origin")
            if git(project, "diff", "--name-only", "HEAD", "origin/main") != str(source):
                raise ValueError("unexpected incoming diff")
            git(project, "merge", "--ff-only", "origin/main")
        if (project / local).read_bytes() != original:
            raise ValueError("Git changed local activation")
        probe(project, "gzlite-0-18-2")
    for project in (direct, managed):
        activate(project)
        probe(project, "gzlite-0-20-0")
        if git(project, "status", "--porcelain"):
            raise ValueError("activation changed the worktree")
    if _inspect("codex", base) != outside or profile.read_bytes() != before:
        raise ValueError("outside state changed")
    print("Both paths verified. Outside discovery and profile unchanged.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp).resolve()
        with patch.dict(os.environ, CODEX_HOME=str(directory / "home")):
            replay(directory)
