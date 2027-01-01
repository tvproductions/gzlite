"""Generated views preserve source narrative and detect edits."""

import unittest

from gzlite.records.project import VIEWS
from gzlite.records.schema import empty_sidecars, parse_sidecars
from gzlite.records.views import changelog_body, render_views


class RecordsViewsTests(unittest.TestCase):
    def test_imported_dated_heading_appears_once(self):
        snapshot = parse_sidecars(empty_sidecars("finch"))
        snapshot.groups["releases"].append(
            dict(id="V-FIRST", state="published", version="0.1.0", history={"position": 1})
        )
        section = "## 0.1.0 — 2027-01-01\n\n- Add export"
        snapshot.groups["changelog"].append(
            dict(
                summary=section,
                origin={"record_id": "bytes:0-39"},
                release={"namespace": "finch", "id": "V-FIRST"},
                position=1,
            )
        )
        self.assertEqual(changelog_body(snapshot), (section + "\n").encode())

    def test_render_preserves_narrative_and_current_crlf(self):
        snapshot = parse_sidecars(empty_sidecars("finch"))
        path = VIEWS["work"]
        rendered = render_views(snapshot, {path: b"# Work\r\n\r\nNotes"})
        self.assertTrue(rendered[path].startswith(b"# Work\r\n\r\nNotes\n"))
        self.assertIn(b"<!-- gzlite:records:v1 work ", rendered[path])
        crlf = rendered[path].replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        self.assertEqual(render_views(snapshot, {path: crlf})[path], crlf)

    def test_edited_view_blocks_full_candidate(self):
        snapshot = parse_sidecars(empty_sidecars("finch"))
        rendered = render_views(snapshot, {})
        path = VIEWS["changelog"]
        closing = b"<!-- /gzlite:records:v1 changelog -->"
        rendered[path] = rendered[path].replace(closing, b"Changed the managed view.\n" + closing)
        with self.assertRaisesRegex(ValueError, "EDITED GENERATED REGION CHANGELOG.md"):
            render_views(snapshot, rendered)

    def test_published_changelog_uses_standard_headings_with_legacy_categories(self):
        snapshot = parse_sidecars(empty_sidecars("finch"))
        release = {"namespace": "finch", "id": "V-FIRST"}
        snapshot.groups["releases"].append(
            dict(id="V-FIRST", state="published", version="0.1.0", history=None)
        )
        snapshot.groups["changelog"].extend(
            [
                dict(
                    category="other",
                    summary="Refine export",
                    origin=None,
                    release=release,
                    position=2,
                ),
                dict(
                    category="added", summary="Add export", origin=None, release=release, position=1
                ),
            ]
        )
        self.assertEqual(
            changelog_body(snapshot),
            b"## 0.1.0\n\n### Added\n\n- Add export\n\n### Changed\n\n- Refine export\n",
        )
        self.assertEqual(snapshot.groups["changelog"][0]["category"], "other")

    def test_roadmap_uses_published_membership_and_preserves_open_intent(self):
        snapshot = parse_sidecars(empty_sidecars("finch"))
        shipped = {"namespace": "finch", "id": "B-SHIPPED"}
        planned = {"namespace": "finch", "id": "B-PLANNED"}
        release_id = "V-FIRST"
        forecast = {"namespace": "finch", "id": release_id}
        release = dict(
            id=release_id,
            type="release",
            version="0.1.0",
            baseline=None,
            state="published",
            impact="minor",
            rationale="First export",
            members=[shipped],
            gates=[],
            publication=None,
            history=None,
        )
        snapshot.groups["releases"].append(release)
        snapshot.records[release_id] = release
        delivered = dict(
            id="M-DONE",
            type="milestone",
            title="Plain-text export",
            capability="Share lists",
            outcomes=[shipped],
            forecast=forecast,
            deferrals=[],
        )
        partial = dict(delivered, id="M-MIXED", outcomes=[shipped, planned])
        deferred = dict(
            delivered,
            id="M-DEFERRED",
            deferrals=[{"scope": "Import", "reason": "Define formats", "revisit": "Pilot"}],
        )
        forecast_only = dict(delivered, id="M-FORECAST", outcomes=[])
        snapshot.groups["roadmap"].extend([delivered, partial, deferred, forecast_only])

        rendered = render_views(snapshot, {})[VIEWS["roadmap"]]
        for item in (b"M-MIXED", b"M-DEFERRED", b"M-FORECAST", rb"B\-PLANNED", b"Define formats"):
            self.assertIn(item, rendered)
        for item in (b"M-DONE", rb"B\-SHIPPED", rb"V\-FIRST"):
            self.assertNotIn(item, rendered)
        self.assertEqual(partial["outcomes"], [shipped, planned])

    def test_nested_json_key_order_does_not_change_generated_bytes(self):
        from gzlite.records.views import _display

        first = {"id": "C-ROW", "statement": "Keep every row"}
        self.assertEqual(_display(first), _display(dict(reversed(list(first.items())))))
