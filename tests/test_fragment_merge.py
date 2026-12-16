"""Public contract for the instruction fragment merge."""

import unittest

from gzlite.fragment_merge import Merge, merge_fragment


class FragmentMergeTests(unittest.TestCase):
    def test_setting_matrix(self):
        blue = b"Fixture setting = blue"
        green = b"Fixture setting = green"
        amber = b"Fixture setting = amber"
        for local, target, expected in (
            (green, blue, green),
            (blue, amber, amber),
            (amber, amber, amber),
        ):
            self.assertEqual(merge_fragment(blue, local, target), Merge(expected, ()))
        result = merge_fragment(blue, green, amber)
        self.assertEqual(result, merge_fragment(blue, green, amber))
        self.assertEqual(len(result.conflicts), 1)
        for value in blue, green, amber, result.conflicts[0].encode():
            self.assertIn(value, result.content)

    def test_prose_boundaries(self):
        self.assertEqual(
            merge_fragment(b"T\nP\nR\nA\nA\nQ\nX\n", b"T\nP\nR\nA\nQ\nX\n", b"T\nP\nR\nA\nQ\nY\n"),
            Merge(b"T\nP\nR\nA\nQ\nY\n", ()),
        )
        self.assertEqual(
            merge_fragment(b"a\nb\nc", b"A\r\nb\r\nc", b"a\nb\nC"),
            Merge(b"A\r\nb\r\nC", ()),
        )
        for base, local, target in (
            (b"a\n", b"a", b"a\nb\n"),
            (b"a\n", b"x\na\n", b"y\na\n"),
            (b"a\nb\n", b"a\n", b"a\nB\n"),
            (b"a\na\nb\n", b"a\nb\n", b"A\na\nb\n"),
            (b"P\nR\nA\nA\nQ\n", b"P\nR\nA\nQ\n", b"P\nR\nB\nA\nQ\n"),
            (b"P\nA\nA\nR\nQ\n", b"P\nA\nB\nR\nQ\n", b"P\nA\nR\nQ\n"),
        ):
            with self.subTest(base=base):
                self.assertEqual(len(merge_fragment(base, local, target).conflicts), 1)

    def test_conflicts_in_order_and_marker_collisions(self):
        result = merge_fragment(b"a\nb\nc", b"x\nb\ny", b"p\nb\nq")
        self.assertEqual(len(result.conflicts), 2)
        first, second = result.conflicts
        self.assertLess(result.content.index(first.encode()), result.content.index(second.encode()))
        for line in result.content.splitlines():
            if line not in (b"a", b"b", b"c", b"x", b"y", b"p", b"q"):
                with self.assertRaises(ValueError):
                    merge_fragment(b"", line, b"")

    def test_invalid_text(self):
        for value in b"\xff", b"a\r\nb\n", b"a\rb", b"\x00":
            with self.assertRaises(ValueError):
                merge_fragment(b"", b"", value)
