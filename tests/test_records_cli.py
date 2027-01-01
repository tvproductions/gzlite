"""Public lite records lifecycle."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from gzlite.records.project import MANAGED, PROFILE, open_project


class RecordsCliTests(unittest.TestCase):
    def test_greenfield_cli_installs_all_twelve_paths_and_verifies_clean_tree(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary).resolve()
            root = parent / "finch"
            root.mkdir()
            subprocess.run(["git", "init", "-q", "-b", "main", str(root)], check=True)
            (root / PROFILE).parent.mkdir()
            (root / PROFILE).write_bytes(b'{"schema_version":1,"profile":"lite"}')
            project = open_project(root)
            plan = parent / "plan.json"

            def command(*args):
                return subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "gzlite",
                        "records",
                        args[0],
                        "--project",
                        str(root),
                        *args[1:],
                    ],
                    capture_output=True,
                    text=True,
                )

            result = command("init", "--namespace", "finch", "--plan", str(plan))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("PLAN    sha256:", result.stdout)
            self.assertTrue(all(not (root / path).exists() for path in MANAGED))
            digest = next(
                line.removeprefix("PLAN    ")
                for line in result.stdout.splitlines()
                if line.startswith("PLAN    ")
            )
            applied = command("init", "--apply", str(plan), "--expect-sha256", digest)
            self.assertEqual(applied.returncode, 0, applied.stderr)
            self.assertIn("APPLIED 12 paths", applied.stdout)
            self.assertTrue(all((root / path).is_file() for path in MANAGED))
            project.git("add", ".")
            project.git(
                "-c",
                "user.name=Finch",
                "-c",
                "user.email=finch@example.invalid",
                "commit",
                "-qm",
                "Initialize",
            )
            checked = command("check", "--require-tracked")
            self.assertEqual(checked.returncode, 0, checked.stderr)
            self.assertIn("12 tracked paths", checked.stdout)
            repeat = command("init", "--plan", str(parent / "repeat.json"))
            self.assertEqual(repeat.returncode, 0, repeat.stderr)
            self.assertIn("NO CHANGES", repeat.stdout)
            self.assertFalse((parent / "repeat.json").exists())

            from gzlite.records.project import SIDECARS
            from gzlite.records.schema import json_bytes, read_json

            sidecar = root / SIDECARS["changelog"]
            document = read_json(sidecar.read_bytes())
            document["records"].append(
                {
                    "id": "C-FIX",
                    "type": "change-entry",
                    "category": "fixed",
                    "summary": "Keep the reading list",
                    "release": None,
                    "position": 1,
                    "work": [],
                    "evidence": [],
                    "origin": None,
                }
            )
            sidecar.write_bytes(json_bytes(document))
            checked = command("check")
            self.assertEqual(checked.returncode, 0, checked.stderr)
            self.assertNotIn(b"Keep the reading list", (root / "CHANGELOG.md").read_bytes())

            from gzlite.records.views import region

            legacy = b"## Unreleased\n\n### Fixed\n\n- Keep the reading list\n"
            path = root / "CHANGELOG.md"
            narrative = b"# Changelog\n\nRelease notes are maintained here.\n\n"
            path.write_bytes(narrative + region("changelog", legacy))
            stale = command("check")
            self.assertEqual(stale.returncode, 1)
            self.assertIn("STALE VIEW CHANGELOG.md", stale.stderr)
            rendered = command("render", "--apply")
            self.assertEqual(rendered.returncode, 0, rendered.stderr)
            self.assertIn("APPLIED 1 path", rendered.stdout)
            self.assertTrue(path.read_bytes().startswith(narrative))
            self.assertNotIn(b"## Unreleased", path.read_bytes())
            self.assertNotIn(b"Keep the reading list", path.read_bytes())
            self.assertEqual(read_json(sidecar.read_bytes()), document)

    def test_brownfield_cutover_retrieves_archive_after_inspection_cleanup(self):
        from gzlite.records.project import SIDECARS
        from gzlite.records.schema import empty_sidecars, json_bytes, read_json
        from gzlite.records.views import sha

        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary).resolve()
            root = parent / "finch"
            root.mkdir()
            subprocess.run(["git", "init", "-q", "-b", "main", str(root)], check=True)
            (root / PROFILE).parent.mkdir()
            (root / PROFILE).write_bytes(b'{"schema_version":1,"profile":"lite"}')
            note = b"### Compatibility for 0.1.0\n\nPlain text remains supported.\n"
            draft = b"- Plan JSON import\n"
            original = (
                b"# Changelog\n\n## 0.1.0\n\n- Add plain-text export\n"
                + note
                + b"\n## Unreleased\n\n"
                + draft
            )
            (root / "CHANGELOG.md").write_bytes(original)
            project = open_project(root)

            def commit(message):
                project.git("add", ".")
                project.git(
                    "-c",
                    "user.name=Finch",
                    "-c",
                    "user.email=finch@example.invalid",
                    "commit",
                    "-qm",
                    message,
                )

            commit("Publish fixture history")
            project.git("tag", "v0.1.0")
            revision = "git-commit:" + project.git("rev-parse", "HEAD").stdout.decode().strip()
            archive = dict(
                locator="CHANGELOG.md", revision=revision, record_id=None, availability="available"
            )
            source = dict(archive, revision="sha256:" + sha(original))
            bound = original.index(b"## 0.1.0")
            item_start = original.index(b"- Add")
            note_start = original.index(note)
            draft_heading = note_start + len(note)
            draft_start = original.index(draft)
            entry = dict(archive, record_id=f"bytes:{item_start}-{note_start}")
            draft_entry = dict(archive, record_id=f"bytes:{draft_start}-{len(original)}")
            group = dict(archive, record_id=f"bytes:{bound}-{draft_heading}")
            release = dict(namespace="finch", id="V-OLD")
            seed = parent / "seed"
            seed.mkdir()
            files = empty_sidecars("finch")
            for name, row in {
                "releases": dict(
                    id="V-OLD",
                    type="release",
                    version="0.1.0",
                    baseline=None,
                    state="published",
                    impact=None,
                    rationale=None,
                    members=[],
                    gates=[],
                    publication=None,
                    history=dict(source=group, publication=archive, position=1),
                ),
                "changelog": dict(
                    id="C-TEXT",
                    type="change-entry",
                    category="added",
                    summary="- Add plain-text export",
                    release=release,
                    position=1,
                    work=[],
                    evidence=[],
                    origin=entry,
                ),
            }.items():
                path = SIDECARS[name]
                document = read_json(files[path])
                document["records"].append(row)
                if name == "changelog":
                    document["records"].append(
                        dict(
                            row,
                            id="C-DRAFT",
                            summary=draft.decode().rstrip(),
                            release=None,
                            origin=draft_entry,
                        )
                    )
                files[path] = json_bytes(document)
            for path, raw in files.items():
                (seed / path.name).write_bytes(raw)
            transfer = parent / "transfer.json"
            transfer.write_bytes(
                json_bytes(
                    {
                        "format": "gzlite-records-transfer/v1",
                        "mappings": [],
                        "changelog": {
                            "source": source,
                            "archive": archive,
                            "insert_at": bound,
                            "entries": [
                                {
                                    "entry": entry,
                                    "destination": {"namespace": "finch", "id": "C-TEXT"},
                                    "release": release,
                                },
                                {
                                    "entry": draft_entry,
                                    "destination": {"namespace": "finch", "id": "C-DRAFT"},
                                    "release": None,
                                },
                            ],
                            "headings": [
                                f"bytes:{bound}-{item_start}",
                                f"bytes:{draft_heading}-{draft_start}",
                            ],
                            "retained": [
                                {"range": f"bytes:0-{bound}", "scope": "general", "context": None},
                                {
                                    "range": f"bytes:{note_start}-{draft_heading}",
                                    "scope": release,
                                    "context": f"bytes:{bound}-{item_start}",
                                },
                            ],
                        },
                    }
                )
            )
            plan = parent / "plan.json"
            inspection = parent / "inspection"

            def command(action, *args, worktree=root):
                return subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "gzlite",
                        "records",
                        action,
                        "--project",
                        str(worktree),
                        *args,
                    ],
                    capture_output=True,
                    text=True,
                )

            preview_args = (
                "init",
                "--namespace",
                "finch",
                "--seed",
                str(seed),
                "--transfer",
                str(transfer),
                "--plan",
                str(plan),
                "--inspect-dir",
                str(inspection),
            )
            missing_context = command(*preview_args)
            self.assertEqual(missing_context.returncode, 1)
            self.assertIn("needs visible context for 0.1.0", missing_context.stderr)
            self.assertFalse(plan.exists())
            self.assertEqual((root / "CHANGELOG.md").read_bytes(), original)
            mapping = read_json(transfer.read_bytes())
            mapping["changelog"]["retained"][1]["context"] = (
                f"bytes:{note_start}-{note_start + note.index(b'\n') + 1}"
            )
            transfer.write_bytes(json_bytes(mapping))
            # The same draft exists in the tagged file. Widening the declared
            # section must not turn it into a published change.
            changes = seed / SIDECARS["changelog"].name
            releases = seed / SIDECARS["releases"].name
            published = read_json(releases.read_bytes())
            entries = read_json(changes.read_bytes())
            history = published["records"][0]["history"]
            history["source"]["record_id"] = f"bytes:{bound}-{len(original)}"
            entries["records"][1].update(release=release, position=2)
            mapping["changelog"]["entries"][1]["release"] = release
            transfer.write_bytes(json_bytes(mapping))
            releases.write_bytes(json_bytes(published))
            changes.write_bytes(json_bytes(entries))
            disputed = command(*preview_args)
            self.assertEqual(disputed.returncode, 1, disputed.stdout)
            self.assertIn("published section", disputed.stderr)
            self.assertFalse(plan.exists())
            self.assertEqual((root / "CHANGELOG.md").read_bytes(), original)
            mapping["changelog"]["entries"][1]["release"] = None
            transfer.write_bytes(json_bytes(mapping))
            releases.write_bytes(files[SIDECARS["releases"]])
            changes.write_bytes(files[SIDECARS["changelog"]])
            project.git("tag", "-d", "v0.1.0")
            missing_tag = command(*preview_args)
            self.assertEqual(missing_tag.returncode, 1, missing_tag.stdout)
            self.assertIn("v0.1.0", missing_tag.stderr)
            project.git("tag", "v0.1.0")
            # A relabelled post-release snapshot can have plausible boundaries.
            # Its digest does not override the changelog at the release tag.
            altered = original.replace(b"plain-text export", b"draft JSON import")
            self.assertEqual(len(altered), len(original))
            published = read_json(releases.read_bytes())
            published["records"][0]["history"]["publication"].update(
                locator="claim.md", revision="sha256:" + sha(altered)
            )
            (root / "claim.md").write_bytes(altered)
            releases.write_bytes(json_bytes(published))
            mismatch = command(*preview_args)
            self.assertEqual(mismatch.returncode, 1, mismatch.stdout)
            self.assertIn("publication", mismatch.stderr)
            # Both files can agree on a post-tag edit. The real tag still governs.
            project.git("add", "claim.md")
            blob = project.git("rev-parse", ":claim.md").stdout.decode().strip()
            edited = dict(archive, revision=f"git-blob:{blob}")
            published["records"][0]["history"]["source"]["revision"] = edited["revision"]
            releases.write_bytes(json_bytes(published))
            entries = read_json(files[SIDECARS["changelog"]])
            for row in entries["records"]:
                row["origin"]["revision"] = edited["revision"]
            entries["records"][0]["summary"] = "- Add draft JSON import"
            changes.write_bytes(json_bytes(entries))
            mapping["changelog"]["archive"] = edited
            mapping["changelog"]["source"]["revision"] = "sha256:" + sha(altered)
            for link in mapping["changelog"]["entries"]:
                link["entry"]["revision"] = edited["revision"]
            transfer.write_bytes(json_bytes(mapping))
            (root / "CHANGELOG.md").write_bytes(altered)
            relabelled = command(*preview_args)
            self.assertEqual(relabelled.returncode, 1, relabelled.stdout)
            self.assertIn("publication", relabelled.stderr)
            project.git("restore", "--staged", "claim.md")
            (root / "claim.md").unlink()
            (root / "CHANGELOG.md").write_bytes(original)
            mapping["changelog"]["archive"] = archive
            mapping["changelog"]["source"] = source
            for link in mapping["changelog"]["entries"]:
                link["entry"]["revision"] = revision
            transfer.write_bytes(json_bytes(mapping))
            changes.write_bytes(files[SIDECARS["changelog"]])
            releases.write_bytes(files[SIDECARS["releases"]])
            preview = command(*preview_args)
            self.assertEqual(preview.returncode, 0, preview.stderr)
            self.assertEqual((root / "CHANGELOG.md").read_bytes(), original)
            self.assertEqual(
                (inspection / "CHANGELOG.md").read_bytes().count(b"- Add plain-text export"), 1
            )
            self.assertTrue((inspection / "CHANGELOG.md").read_bytes().endswith(note))
            self.assertNotIn(draft, (inspection / "CHANGELOG.md").read_bytes())
            digest = next(
                line.removeprefix("PLAN    ")
                for line in preview.stdout.splitlines()
                if line.startswith("PLAN    ")
            )
            independent = original + b"\nMaintainer edit.\n"
            (root / "CHANGELOG.md").write_bytes(independent)
            stale = command("init", "--apply", str(plan), "--expect-sha256", digest)
            self.assertNotEqual(stale.returncode, 0)
            self.assertIn("STALE", stale.stderr)
            self.assertEqual((root / "CHANGELOG.md").read_bytes(), independent)
            self.assertFalse((root / SIDECARS["changelog"]).exists())
            (root / "CHANGELOG.md").write_bytes(original)
            applied = command("init", "--apply", str(plan), "--expect-sha256", digest)
            self.assertEqual(applied.returncode, 0, applied.stderr)
            commit("Adopt lite records")
            plan.unlink()
            import shutil

            shutil.rmtree(inspection)
            clean = parent / "clean"
            project.git("clone", "-q", str(root), str(clean))
            checked = command("check", "--require-tracked", worktree=clean)
            self.assertEqual(checked.returncode, 0, checked.stderr)
            self.assertIn("12 tracked paths", checked.stdout)
            checkout = open_project(clean)
            checkout.git("checkout", "--detach", "HEAD")
            detached = command("check", "--require-tracked", worktree=clean)
            self.assertEqual(detached.returncode, 0, detached.stderr)
            shallow = parent / "shallow"
            project.git("clone", "-q", "--depth", "1", root.as_uri(), str(shallow))
            pending = command("check", "--require-tracked", worktree=shallow)
            self.assertEqual(pending.returncode, 1)
            self.assertIn("PENDING shallow governing history", pending.stderr)
            changelog = clean / SIDECARS["changelog"]
            document = read_json(changelog.read_bytes())
            saved = document["records"][0]
            for records in ([], [dict(saved, origin=None, summary="Rewrite published history")]):
                with self.subTest(records=records):
                    document["records"] = records
                    changelog.write_bytes(json_bytes(document))
                    original_view = (clean / "CHANGELOG.md").read_bytes()
                    rejected = command("render", "--apply", worktree=clean)
                    self.assertEqual(rejected.returncode, 1, rejected.stderr)
                    diagnostic = (
                        "historical changelog entry needs an archived origin"
                        if records
                        else "published changelog entries differ"
                    )
                    self.assertIn(diagnostic, rejected.stderr)
                    self.assertEqual((clean / "CHANGELOG.md").read_bytes(), original_view)
