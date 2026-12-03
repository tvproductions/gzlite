"""Generated views preserve source narrative and detect edits."""

import unittest

from gzlite.records.project import VIEWS
from gzlite.records.schema import empty_sidecars, parse_sidecars
from gzlite.records.views import render_views


class RecordsViewsTests(unittest.TestCase):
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
        self.assertIn(b"## Unreleased", rendered.get(path, b""))
        rendered[path] = rendered[path].replace(b"## Unreleased", b"## Changed")
        with self.assertRaisesRegex(ValueError, "EDITED GENERATED REGION CHANGELOG.md"):
            render_views(snapshot, rendered)

    def test_nested_json_key_order_does_not_change_generated_bytes(self):
        from gzlite.records.views import _display

        first = {"id": "C-ROW", "statement": "Keep every row"}
        self.assertEqual(_display(first), _display(dict(reversed(list(first.items())))))
