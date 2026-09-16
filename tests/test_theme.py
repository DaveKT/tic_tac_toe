import os
import re
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import theme

HEX_COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")


def _channel(value):
    c = value / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def _luminance(hex_color):
    r = int(hex_color[1:3], 16)
    g = int(hex_color[3:5], 16)
    b = int(hex_color[5:7], 16)
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def _contrast(fg, bg):
    a, b = _luminance(fg), _luminance(bg)
    lighter, darker = max(a, b), min(a, b)
    return (lighter + 0.05) / (darker + 0.05)


class TestTheme(unittest.TestCase):
    def test_themes_contains_light_and_dark(self):
        self.assertEqual(set(theme.THEMES), {"light", "dark"})

    def test_default_theme_is_a_known_theme(self):
        self.assertIn(theme.DEFAULT_THEME, theme.THEMES)

    def test_palettes_have_identical_token_sets(self):
        self.assertEqual(set(theme.LIGHT), set(theme.TOKENS))
        self.assertEqual(set(theme.DARK), set(theme.TOKENS))

    def test_all_values_are_hex_colors(self):
        for name, pal in theme.THEMES.items():
            for token, value in pal.items():
                self.assertRegex(value, HEX_COLOR, f"{name}.{token}")

    def test_dark_window_is_darker_than_light_window(self):
        self.assertLess(
            _luminance(theme.DARK["window_bg"]),
            _luminance(theme.LIGHT["window_bg"]),
        )

    def test_text_contrast_meets_wcag_aa(self):
        for name, pal in theme.THEMES.items():
            self.assertGreaterEqual(
                _contrast(pal["text_fg"], pal["window_bg"]), 4.5, f"{name} text_fg"
            )
            for token in ("cell_fg", "x_fg", "o_fg"):
                self.assertGreaterEqual(
                    _contrast(pal[token], pal["cell_bg"]), 4.5, f"{name} {token}"
                )

    def test_palette_returns_requested_theme(self):
        self.assertEqual(theme.palette("dark"), theme.DARK)
        self.assertEqual(theme.palette("light"), theme.LIGHT)

    def test_palette_falls_back_for_bad_names(self):
        default = theme.THEMES[theme.DEFAULT_THEME]
        for bad in ("nonsense", "", None, 5, ["dark"]):
            self.assertEqual(theme.palette(bad), default)

    def test_palette_returns_a_copy(self):
        pal = theme.palette("dark")
        pal["window_bg"] = "#ff0000"
        self.assertNotEqual(theme.DARK["window_bg"], "#ff0000")

    def test_toggle_round_trips(self):
        self.assertEqual(theme.toggle("light"), "dark")
        self.assertEqual(theme.toggle("dark"), "light")
        self.assertEqual(theme.toggle(theme.toggle("dark")), "dark")

    def test_toggle_normalizes_bad_names_first(self):
        self.assertEqual(theme.toggle("garbage"), theme.toggle(theme.DEFAULT_THEME))

    def test_mark_color(self):
        pal = theme.palette("dark")
        self.assertEqual(theme.mark_color(pal, "X"), pal["x_fg"])
        self.assertEqual(theme.mark_color(pal, "O"), pal["o_fg"])
        self.assertEqual(theme.mark_color(pal, " "), pal["cell_fg"])


if __name__ == "__main__":
    unittest.main()
