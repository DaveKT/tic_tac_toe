"""Color palettes for the UI.

Pure data and lookups — this module must never import tkinter, so it stays
testable on a headless CI runner. `gui.py` names a token; it never names a color.

Note on macOS: the app forces the `clam` ttk theme rather than the native `aqua`
one, because aqua draws native controls and discards any background/foreground
set via ttk.Style. Tk 9 does expose a native dark switch
(`::tk::unsupported::MacWindowStyle appearance . darkaqua`), but it does not
exist on the Tk 8.5 that ships with the macOS system Python, which README.md
documents as a supported way to launch the game.
"""

LIGHT_NAME = "light"
DARK_NAME = "dark"
DEFAULT_THEME = LIGHT_NAME

TOKENS = (
    "window_bg",
    "text_fg",
    "disabled_fg",
    "control_bg",
    "control_active_bg",
    "cell_bg",
    "cell_hover_bg",
    "cell_fg",
    "cell_border",
    "x_fg",
    "o_fg",
    "menu_bg",
    "menu_fg",
)

LIGHT = {
    "window_bg": "#ececec",
    "text_fg": "#1c1c1e",
    "disabled_fg": "#8e8e93",
    "control_bg": "#dcdcdc",
    "control_active_bg": "#cacaca",
    "cell_bg": "#ffffff",
    "cell_hover_bg": "#ededed",
    "cell_fg": "#1c1c1e",
    "cell_border": "#c8c8cc",
    "x_fg": "#1565c0",
    "o_fg": "#c62828",
    "menu_bg": "#ffffff",
    "menu_fg": "#1c1c1e",
}

DARK = {
    "window_bg": "#1e1f22",
    "text_fg": "#e8e8ea",
    "disabled_fg": "#9a9aa0",
    "control_bg": "#3a3d41",
    "control_active_bg": "#4a4e54",
    "cell_bg": "#2a2c30",
    "cell_hover_bg": "#3a3d41",
    "cell_fg": "#e8e8ea",
    "cell_border": "#15161a",
    "x_fg": "#6fa8ff",
    "o_fg": "#ff7b72",
    "menu_bg": "#2b2d30",
    "menu_fg": "#e8e8ea",
}

THEMES = {LIGHT_NAME: LIGHT, DARK_NAME: DARK}


def is_valid(name) -> bool:
    return isinstance(name, str) and name in THEMES


def normalize(name) -> str:
    """Return a usable theme name, falling back to the default. Never raises."""
    return name if is_valid(name) else DEFAULT_THEME


def palette(name) -> dict:
    """Return a copy of a palette, so callers cannot mutate the constants."""
    return dict(THEMES[normalize(name)])


def toggle(name) -> str:
    return DARK_NAME if normalize(name) == LIGHT_NAME else LIGHT_NAME


def mark_color(pal, mark) -> str:
    """Color for a board cell holding `mark` ("X", "O", or empty)."""
    if mark == "X":
        return pal["x_fg"]
    if mark == "O":
        return pal["o_fg"]
    return pal["cell_fg"]
