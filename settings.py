import json
import pathlib

import theme

_SETTINGS_FILE = pathlib.Path(__file__).parent / "settings.json"


class SettingsStore:
    """Persistent user preferences.

    Deliberately mirrors StatsTracker. Kept in its own file rather than sharing
    stats.json because StatsTracker.reset() rebuilds its dict from _KEYS, which
    would wipe the theme every time the user clicked "Reset Stats".
    """

    def __init__(self, path: pathlib.Path = _SETTINGS_FILE):
        self._path = path
        self._theme = theme.DEFAULT_THEME

    def load(self) -> None:
        try:
            data = json.loads(self._path.read_text())
            self._theme = theme.normalize(data.get("theme"))
        except Exception:
            self._theme = theme.DEFAULT_THEME

    def save(self) -> None:
        # Unlike StatsTracker.save, failures are swallowed: this runs from a UI
        # callback, and losing a cosmetic preference beats crashing the toggle.
        try:
            tmp = self._path.with_suffix(".json.tmp")
            tmp.write_text(json.dumps({"theme": self._theme}, indent=2))
            tmp.replace(self._path)
        except Exception:
            pass

    def set_theme(self, name) -> None:
        self._theme = theme.normalize(name)
        self.save()

    @property
    def theme(self) -> str: return self._theme
