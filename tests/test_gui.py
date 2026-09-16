"""GUI smoke tests.

These need a real display, so they skip automatically on the headless CI runner.
They cover the parts of the dark-mode change that the pure theme/settings tests
cannot reach — but note that no assertion here can prove the window *looks*
dark: cget() returns whatever was set even when a native renderer ignores it.
Visual confirmation on macOS stays a manual step.
"""

import os
import sys
import pathlib
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

try:
    import tkinter as tk
except ImportError:  # pragma: no cover - platform without Tk
    tk = None

if tk is not None:
    import theme
    from gui import TicTacToeApp
    from settings import SettingsStore
    from stats import StatsTracker


@unittest.skipIf(tk is None, "tkinter is not available")
class TestTicTacToeApp(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            raise unittest.SkipTest(f"no display available: {exc}")
        self.root.withdraw()
        self._tmpdir = tempfile.TemporaryDirectory()
        tmp = pathlib.Path(self._tmpdir.name)
        self.settings_path = tmp / "settings.json"
        self.app = TicTacToeApp(
            self.root,
            settings=SettingsStore(self.settings_path),
            stats=StatsTracker(tmp / "stats.json"),
        )

    def tearDown(self):
        self.root.destroy()
        self._tmpdir.cleanup()

    def test_board_has_nine_cells(self):
        self.assertEqual(len(self.app.cells), 9)

    def test_starts_in_light_theme(self):
        self.assertFalse(self.app.dark_var.get())
        self.assertEqual(self.root.cget("bg"), theme.LIGHT["window_bg"])

    def test_cell_click_places_a_mark(self):
        self.app._on_cell_click(0)
        self.assertEqual(self.app.board.cells[0], "X")
        self.assertEqual(self.app.cells[0].cget("text"), "X")
        self.assertEqual(self.app.cells[0].cget("fg"), theme.LIGHT["x_fg"])

    def test_toggle_theme_repaints_and_persists(self):
        self.app.dark_var.set(True)
        self.app._toggle_theme()

        self.assertEqual(self.root.cget("bg"), theme.DARK["window_bg"])
        for cell in self.app.cells:
            self.assertEqual(cell.cget("bg"), theme.DARK["cell_bg"])

        reloaded = SettingsStore(self.settings_path)
        reloaded.load()
        self.assertEqual(reloaded.theme, "dark")

    def test_toggle_back_to_light(self):
        self.app.dark_var.set(True)
        self.app._toggle_theme()
        self.app.dark_var.set(False)
        self.app._toggle_theme()
        self.assertEqual(self.root.cget("bg"), theme.LIGHT["window_bg"])

    def test_marks_keep_their_colors_across_a_toggle(self):
        self.app._on_cell_click(0)
        self.app._on_cell_click(1)
        self.app.dark_var.set(True)
        self.app._toggle_theme()
        self.assertEqual(self.app.cells[0].cget("fg"), theme.DARK["x_fg"])
        self.assertEqual(self.app.cells[1].cget("fg"), theme.DARK["o_fg"])

    def test_reset_stats_does_not_change_theme(self):
        self.app.dark_var.set(True)
        self.app._toggle_theme()
        self.app._reset_stats()
        self.assertTrue(self.app.dark_var.get())
        self.assertEqual(self.root.cget("bg"), theme.DARK["window_bg"])


if __name__ == "__main__":
    unittest.main()
