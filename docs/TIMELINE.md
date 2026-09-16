# Project Timeline

## 2026-04-29 — v1: Initial Release
**Commit:** `1496aac` — Initial commit: Tic Tac Toe (Tkinter + minimax)
**Commit:** `065d8a5` — Add README

- Built Tkinter GUI with a 3x3 board rendered as button widgets
- Implemented three game modes: Human vs Human, Human vs Computer, Computer vs Computer
- Implemented unbeatable minimax AI (`ai.py`)
- Pure-logic `Board` class (`game.py`) separated from the UI layer
- Computer moves scheduled with `root.after()` so the UI animates between turns
- Entry point in `main.py`
- 16 unit tests covering board logic and AI behavior (`test_game.py`, `test_ai.py`)
- Zero third-party dependencies

---

## 2026-04-30 — v2: Persistent Statistics
**Commit:** `d3dab27` — Added score keeping

- Added `stats.py` with a `StatsTracker` class that tracks X wins, O wins, and draws
- Stats saved to `stats.json` using atomic writes (write-then-rename) to prevent corruption
- Stats displayed in the GUI at all times; survive app restarts
- Added **Reset Stats** button to clear persisted data
- Added `.gitignore` entry to exclude `stats.json` from version control
- Added `tests/test_stats.py` with 10 new unit tests for `StatsTracker`

---

## 2026-05-20 — v3: Difficulty Levels (Beatable Computer)
**Commit:** `58bcc63` — Added new levels feature
**Commit:** `7ca4822` — Updated the readme for difficulty levels.

- Added **Easy** difficulty: depth-limited minimax (`max_depth=2`) that takes immediate wins and blocks immediate losses, but misses forks and multi-move combinations — beatable with good play
- **Hard** difficulty retains the original unbeatable minimax
- Difficulty dropdown added to the control bar, enabled only in Human vs Computer mode
- Computer vs Computer always plays at full strength regardless of difficulty setting
- `ai.py`: `minimax()` gains optional `max_depth` parameter; `best_move()` gains a `difficulty` parameter
- Added 5 new unit tests to `test_ai.py` (easy takes wins, easy blocks losses, easy is beatable, hard is never beaten)
- README updated with difficulty level documentation

---

## 2026-05-20 — Documentation & Planning Updates
**Commit:** `aac96fc` — Added feature ideas for training sessions with developers.
**Commit:** `0a8fca4` — Updated feature ideas with completed feature.

- Added `FEATURE_IDEAS.md` with planned improvements:
  - Sync stats to play mode (reset stats on mode change)
  - Add classic hash-grid lines to the UI
  - ~~Beatable computer option~~ (completed in v3, struck through)

---

## 2026-05-21 — Security Review & Repository Organisation

- Full security review of all source files (`main.py`, `game.py`, `ai.py`, `gui.py`, `stats.py`)
- No exploitable vulnerabilities found; findings documented in `docs/SECURITY_REPORT.md`
- Moved project documentation (`PLAN.md`, `TIMELINE.md`, `FEATURE_IDEAS.md`, `SECURITY_REPORT.md`) into a new `docs/` folder
- Updated `README.md` project layout section to reflect the new structure
- Added two new feature ideas to `docs/FEATURE_IDEAS.md`: Online Multiplayer and Dark Mode

---

## 2026-06-17 — v4: Bug Fix — Reset Stats Clears Winner Message

- **Fixed:** Clicking "Reset Stats" after a game ended (e.g. "X wins!") left the winner message displayed in the status bar
- `_reset_stats()` now calls `_new_game()` instead of only `_refresh_stats()`, so the board, status label, and statistics are all reset together
- All 31 existing tests continue to pass

---

## 2026-09-16 — v5: Dark Mode
**Commit:** `dd15471` — Add dark mode with light/dark palettes and persisted preference

- **Added:** a **Dark** checkbox beside Reset Stats that switches the window, board, and text to a dark palette, repainting the live window instantly and persisting across restarts
- New `theme.py` — 13 color tokens in `LIGHT`/`DARK` palettes plus `palette()`/`toggle()`/`mark_color()`; imports no tkinter, so it is testable headlessly
- New `settings.py` — `SettingsStore` mirroring `StatsTracker` (atomic write, validated load); kept out of `stats.json` because `StatsTracker.reset()` would have wiped the theme on every Reset Stats
- Forced the `clam` ttk theme for both palettes: the macOS default `aqua` theme discards colors set via `ttk.Style`, and using one theme for both modes means toggling changes colors without shifting widget metrics
- Board cells changed from `tk.Button` to `tk.Label` with `<Button-1>` bindings — classic buttons ignore `-background` on macOS, so the board could not otherwise go dark; hover feedback added via `<Enter>`/`<Leave>`
- X and O now render in per-mark colors so the board stays legible on a dark surface
- Fixed `side_menu` being left enabled at startup in Human vs Human mode, and replaced a literal `" "` with `game.EMPTY` in `_on_cell_click`
- 29 new tests (31 → 60): 12 for the palettes (token parity, hex format, WCAG AA contrast), 10 for settings persistence, 7 display-guarded GUI smoke tests that skip on CI
- Known limitation: `ttk.OptionMenu` dropdown popups are OS-rendered `tk.Menu` widgets on macOS and may stay light
