import os
import sys
import json
import pathlib
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import theme
from settings import SettingsStore


class TestSettingsStore(unittest.TestCase):
    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self._path = pathlib.Path(self._tmpdir.name) / "settings.json"

    def tearDown(self):
        self._tmpdir.cleanup()

    def _store(self):
        s = SettingsStore(self._path)
        s.load()
        return s

    def test_default_theme_when_no_file(self):
        self.assertEqual(self._store().theme, theme.DEFAULT_THEME)

    def test_set_theme_persists_across_instances(self):
        s1 = self._store()
        s1.set_theme("dark")
        self.assertEqual(s1.theme, "dark")

        s2 = self._store()
        self.assertEqual(s2.theme, "dark")

    def test_load_missing_file_no_crash(self):
        missing = pathlib.Path(self._tmpdir.name) / "nonexistent.json"
        s = SettingsStore(missing)
        s.load()
        self.assertEqual(s.theme, theme.DEFAULT_THEME)

    def test_load_corrupt_json_no_crash(self):
        self._path.write_text("not valid json {{{")
        self.assertEqual(self._store().theme, theme.DEFAULT_THEME)

    def test_load_unknown_theme_value_falls_back(self):
        self._path.write_text(json.dumps({"theme": "purple"}))
        self.assertEqual(self._store().theme, theme.DEFAULT_THEME)

    def test_load_non_string_theme_falls_back(self):
        self._path.write_text(json.dumps({"theme": 5}))
        self.assertEqual(self._store().theme, theme.DEFAULT_THEME)

    def test_load_empty_object_uses_defaults(self):
        self._path.write_text(json.dumps({}))
        self.assertEqual(self._store().theme, theme.DEFAULT_THEME)

    def test_set_theme_normalizes_invalid_value(self):
        s = self._store()
        s.set_theme("dark")
        s.set_theme("NEON")
        self.assertEqual(s.theme, theme.DEFAULT_THEME)
        self.assertEqual(json.loads(self._path.read_text())["theme"], theme.DEFAULT_THEME)

    def test_atomic_save_no_leftover_tmp(self):
        s = self._store()
        s.set_theme("dark")
        self.assertFalse(self._path.with_suffix(".json.tmp").exists())

    def test_save_survives_unwritable_path(self):
        s = SettingsStore(pathlib.Path(self._tmpdir.name) / "no_such_dir" / "settings.json")
        s.load()
        s.set_theme("dark")
        self.assertEqual(s.theme, "dark")


if __name__ == "__main__":
    unittest.main()
