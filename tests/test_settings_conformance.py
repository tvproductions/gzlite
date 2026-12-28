"""Exercise strict parsing of a product's versioned settings document."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gzlite.runtime_settings import publisher_settings
from gzlite.settings_document import read_settings_document


class SettingsDocumentTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.file = Path(temporary.name).resolve() / "settings.json"

    def test_versioned_application_owned_values_are_preserved(self):
        self.file.write_text('{"schema_version":2,"output":{"enabled":true}}', encoding="utf-8")
        self.assertEqual(
            read_settings_document(self.file),
            {"schema_version": 2, "output": {"enabled": True}},
        )

    def test_missing_file_fails(self):
        with self.assertRaisesRegex(ValueError, "settings.json.*required"):
            read_settings_document(self.file)

    def test_publisher_validates_file_before_applying_overrides(self):
        self.file.write_text('{"schema_version":1,"repository":"fixture-file"}', encoding="utf-8")
        profile = str(self.file.parent)
        environment = {"GZLITE_CONFIG": str(self.file), "USERPROFILE": profile, "HOME": profile}
        with mock.patch.dict(os.environ, environment, clear=True):
            self.assertEqual(publisher_settings().repository, "fixture-file")
            with mock.patch.dict(os.environ, GZLITE_VENDOR_REPOSITORY="fixture-environment"):
                self.assertEqual(publisher_settings().repository, "fixture-environment")
                self.assertEqual(
                    publisher_settings({"repository": "fixture-explicit"}).repository,
                    "fixture-explicit",
                )
                self.file.write_text('{"schema_version":1}', encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "unsupported publisher settings"):
                    publisher_settings()

    def test_bad_file_fails_without_echoing_values(self):
        for invalid in (
            '["private-fixture"]',
            '{"example":"private-fixture"}',
            '{"schema_version":true,"example":"private-fixture"}',
            '{"schema_version":0,"example":"private-fixture"}',
            '{"schema_version":1,"example":{"key":"private-fixture","key":null}}',
            '{"schema_version":1,"example":"private-fixture","score":1e9999}',
            '{"schema_version":1,"example":"private-fixture","score":NaN}',
            '{"schema_version":1,"example":"private-fixture"',
        ):
            with self.subTest(invalid=invalid):
                self.file.write_text(invalid, encoding="utf-8")
                with self.assertRaises(ValueError) as error:
                    read_settings_document(self.file)
                self.assertIn("settings.json", str(error.exception))
                self.assertNotIn("private-fixture", str(error.exception))
