"""Exercise the producer release guard against small Git repositories."""

import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from gzlite import cli
from gzlite.gitenv import clean_git_env
from gzlite.native_identity import marketplace_name

MANIFESTS = (
    "plugins/gzlite/.claude-plugin/plugin.json",
    "plugins/gzlite/.codex-plugin/plugin.json",
)


class ReleaseIntegrityTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.git("init", "--quiet", "--initial-branch=main")
        self.versions("0.13.0")
        self.changelog("0.13.0")
        self.baseline = self.commit()
        self.git("tag", "-a", "v0.13.0", "-m", "baseline")

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", *args],
            cwd=self.root,
            env=clean_git_env(),
            capture_output=True,
            check=True,
            text=True,
            encoding="utf-8",
        ).stdout.strip()

    def put(self, name: str, content: str) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def versions(self, version: str) -> None:
        self.put("bundle.json", json.dumps({"template_version": version}))
        self.put("pyproject.toml", f'[project]\nversion = "{version}"\n')
        for path in (".agents/plugins/marketplace.json", ".claude-plugin/marketplace.json"):
            self.put(path, json.dumps({"name": marketplace_name(version)}))
        for path in MANIFESTS:
            self.put(path, json.dumps({"name": "gzlite", "version": version}))

    def changelog(self, *versions: str) -> None:
        self.put(
            "CHANGELOG.md",
            "# Changelog\n\n## Unreleased\n"
            + "".join(f"\n## {version} — 2026-11-28\n" for version in versions),
        )

    def commit(self) -> str:
        self.git("add", ".")
        self.git("commit", "--quiet", "-m", "fixture")
        return self.git("rev-parse", "HEAD")

    def candidate(
        self, *, tagged: bool = True, lightweight: bool = False, include_manifests: bool = True
    ) -> str:
        self.versions("0.14.0")
        if not include_manifests:
            for path in MANIFESTS:
                (self.root / path).unlink()
        self.changelog("0.14.0", "0.13.0")
        revision = self.commit()
        if tagged:
            self.git("tag", "v0.14.0") if lightweight else self.git(
                "tag", "-a", "v0.14.0", "-m", "release"
            )
        return revision

    def check(
        self, *, published: bool = False, releases: dict[str, str] | None = None
    ) -> list[dict[str, str]]:
        from gzlite.release_check import check_release_integrity

        tags = {
            tag: self.git("rev-parse", f"{tag}^{{commit}}") for tag in self.git("tag").splitlines()
        }
        return check_release_integrity(self.root, published=published, tags=tags, releases=releases)

    def test_cli_returns_findings_for_untagged_dated_release(self):
        self.candidate(tagged=False)
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            try:
                code = cli.main(["release", "check", "--project", str(self.root)])
            except SystemExit as error:
                code = error.code
        self.assertEqual(code, 1, stderr.getvalue())
        self.assertIn("v0.14.0", stdout.getvalue())

    def test_clean_release(self):
        target = self.candidate()
        self.assertEqual(self.check(), [])
        self.assertEqual(
            self.check(published=True, releases={"v0.13.0": self.baseline, "v0.14.0": target}), []
        )

    def major_candidate(self) -> None:
        self.versions("1.0.0")
        self.changelog("1.0.0", "0.13.0")
        self.commit()
        self.git("tag", "-a", "v1.0.0", "-m", "major candidate")

    def test_cli_blocks_major_without_a_committed_prd(self):
        self.major_candidate()
        self.put(
            "ROADMAP.md",
            "## Selected 1.0.0 scope\n- PRD: [Product requirements](docs/first-major.md)\n",
        )
        self.put("docs/first-major.md", "# GZ Lite 1.0.0 PRD\n\nVerify clean adoption.\n")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.main(["release", "check", "--project", str(self.root)]), 1)
        self.assertEqual(
            [finding["check"] for finding in json.loads(out.getvalue())], ["major-prd"]
        )

    def first_major(self):
        self.put(
            "ROADMAP.md",
            "## Selected 1.0.0 scope\n- PRD: [Product requirements](docs/first-major.md)\n",
        )
        self.put("docs/first-major.md", "# GZ Lite 1.0.0 PRD\n\nVerify clean adoption.\n")
        self.major_candidate()

    def test_major_accepts_a_version_specific_prd_at_the_release_commit(self):
        self.first_major()
        self.assertEqual(self.check(), [])

    def second_major(self, outcome: str):
        self.first_major()
        self.versions("2.0.0")
        self.changelog("2.0.0", "1.0.0", "0.13.0")
        self.put(
            "ROADMAP.md",
            "## Selected 2.0.0 scope\n- PRD: [New requirements](docs/second-major.md)\n",
        )
        self.put("docs/second-major.md", f"# GZ Lite 2.0.0 PRD\n\n{outcome}\n")
        self.commit()
        self.git("tag", "-a", "v2.0.0", "-m", "second major")

    def test_major_rejects_a_retitle_even_at_a_new_path(self):
        self.second_major("Verify  clean\nadoption.")
        self.put("docs/second-major.md", "# GZ Lite 2.0.0 PRD\n\nRestore local edits.\n")
        (finding,) = self.check()
        self.assertEqual(finding["check"], "major-prd")
        self.assertIn("v1.0.0", finding["message"])

    def test_major_compares_tagged_prds_even_when_the_changelog_drops_a_major(self):
        self.second_major("Verify clean adoption.")
        self.changelog("2.0.0", "0.13.0")
        (finding,) = self.check()
        self.assertEqual(finding["check"], "major-prd")
        self.assertIn("v1.0.0", finding["message"])

    def test_major_accepts_new_outcomes_in_the_second_tag(self):
        self.second_major("Restore local edits.")
        self.assertEqual(self.check(), [])

    def test_major_rejects_another_versions_prd(self):
        self.put(
            "ROADMAP.md",
            "## Selected 1.0.0 scope\n- PRD: [Product requirements](docs/first-major.md)\n",
        )
        self.put("docs/first-major.md", "# GZ Lite 2.0.0 PRD\n\nVerify clean adoption.\n")
        self.major_candidate()
        self.assertEqual([finding["check"] for finding in self.check()], ["major-prd"])

    def test_major_rejects_a_prd_link_present_only_in_an_example(self):
        self.put(
            "ROADMAP.md",
            "## Selected 1.0.0 scope\n"
            "```md\n- PRD: [Product requirements](docs/first-major.md)\n```\n",
        )
        self.put("docs/first-major.md", "# GZ Lite 1.0.0 PRD\n\nVerify clean adoption.\n")
        self.major_candidate()
        self.assertEqual([finding["check"] for finding in self.check()], ["major-prd"])

    def test_tag_on_wrong_bundle(self):
        self.candidate(tagged=False)
        self.git("tag", "-a", "v0.14.0", self.baseline, "-m", "wrong target")
        self.assertIn("tag-version", {item["check"] for item in self.check()})

    def test_lightweight_tag_is_refused(self):
        self.candidate(lightweight=True)
        self.assertIn("annotated-tag", {item["check"] for item in self.check()})

    def test_mirror_disagreement(self):
        self.candidate()
        self.put("pyproject.toml", '[project]\nversion = "0.13.0"\n')
        self.put(".claude-plugin/marketplace.json", '{"name": "other"}')
        self.assertEqual(
            {item["artifact"] for item in self.check() if item["check"] == "version-mirror"},
            {"pyproject.toml", ".claude-plugin/marketplace.json"},
        )

    def test_working_manifest_versions_are_mirrors(self):
        self.candidate()
        self.put(MANIFESTS[0], '{"version": "0.13.0"}')
        (self.root / MANIFESTS[1]).unlink()
        self.assertEqual(
            {item["artifact"] for item in self.check() if item["check"] == "version-mirror"},
            set(MANIFESTS),
        )

    def test_only_tags_from_016_require_manifests(self):
        self.candidate(include_manifests=False)
        self.versions("0.16.0")
        self.changelog("0.16.0", "0.14.0", "0.13.0")
        self.put(MANIFESTS[0], '{"version": "0.14.0"}')
        self.commit()
        self.git("tag", "-a", "v0.16.0", "-m", "release")
        self.versions("0.16.0")
        self.assertEqual(
            [(item["check"], item["artifact"]) for item in self.check()],
            [("release-commit", "v0.16.0")],
        )

    def test_wrong_published_target(self):
        self.candidate()
        findings = self.check(
            published=True, releases={"v0.13.0": self.baseline, "v0.14.0": self.baseline}
        )
        self.assertEqual([item["artifact"] for item in findings], ["v0.14.0"])

    def test_premature_metadata_bump(self):
        self.versions("0.14.0")
        self.commit()
        self.assertIn("version-ahead", {item["check"] for item in self.check()})
        self.changelog("0.14.0", "0.13.0")
        self.commit()
        self.git("tag", "-a", "v0.14.0", "-m", "late release")
        self.assertIn("release-commit", {item["check"] for item in self.check()})
