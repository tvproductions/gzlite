"""Exercise the Codex subprocess and skill inventory boundaries."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gzlite import cli, codex_native


class DiscoveryTests(unittest.TestCase):
    def test_discovery_releases_a_launcher_with_a_forwarding_child(self):
        responder = """
import json, sys
data = [dict(codexHome='.'), dict(config={}, layers=[]), dict(data=[dict(errors=[],skills=[])])]
for line in sys.stdin:
    if request_id := json.loads(line).get('id'):
        print(json.dumps(dict(id=request_id, result=data[request_id - 1])), flush=True)
"""
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "app-server").write_text(
                "import subprocess, sys\n"
                f"subprocess.run([sys.executable, '-c', {responder!r}], check=True)\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "import sys; from pathlib import Path; from gzlite.codex_native import _inspect; "
                    "assert _inspect(sys.executable, Path.cwd()).config == {}",
                ],
                cwd=root,
                timeout=12,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_discovery_rejects_missing_untracked_or_duplicate_non_entry_skills(self):
        root = Path.cwd()
        outside = root.parent
        baseline = codex_native.Discovery(outside, {}, [], frozenset())
        binding = codex_native.Binding(
            root, "fixture", "1.0.0", "a" * 40, {"source": "https://example.test/repo"}, True
        )
        with (
            mock.patch("shutil.which", return_value="codex"),
            mock.patch.object(codex_native, "_inspect", return_value=baseline),
        ):
            session = codex_native.Preparation(binding, outside)
        cache = outside / "plugins/cache/fixture/gzs"
        expected = ("gzs:check-types", cache / "skills/check-types/SKILL.md")
        session.observed = frozenset([expected])
        for skills, error in (
            ([], "did not discover pinned skills"),
            ([expected, ("gzs:extra", cache / "skills/extra/SKILL.md")], "unexpected skills"),
            ([expected, ("gzs:check-types", outside / "unrelated/SKILL.md")], "duplicate skills"),
        ):
            with self.subTest(error=error), self.assertRaisesRegex(cli.AdoptionError, error):
                observed = codex_native.Discovery(outside, {}, [], frozenset(skills))
                session._check_skills(observed, unique=True)
