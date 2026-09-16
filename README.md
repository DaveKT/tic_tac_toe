[![Tic Tac Toe](https://github.com/DaveKT/tic_tac_toe/actions/workflows/python-app.yml/badge.svg)](https://github.com/DaveKT/tic_tac_toe/actions/workflows/python-app.yml)

# Tic Tac Toe

A small Python tic-tac-toe game with a Tkinter GUI, three game modes, a minimax AI with selectable difficulty, and persistent per-player statistics.

## Features

- **Three modes:** Human vs Human, Human vs Computer, Computer vs Computer
- **Two difficulty levels** in Human vs Computer mode:
  - **Hard** — unbeatable minimax; the best you can do is draw
  - **Easy** — depth-limited minimax that takes wins and blocks immediate losses, but misses forks and multi-move combinations; beatable with good play
- **Pick your side** (X or O) when playing against the computer
- **Persistent statistics** — X wins, O wins, and draws are tracked across sessions and saved to `stats.json`; click **Reset Stats** to clear them
- **Dark mode** — tick **Dark** to switch the window, board, and text to a dark palette; the choice applies instantly and is remembered across sessions in `settings.json`
- **Pure-logic core** separated from the UI, so it's easy to test and extend
- **Zero third-party dependencies** — just Python's standard library

## Project layout

```
tic_tac_toe/
├── main.py          # Entry point — launches the Tkinter GUI
├── game.py          # Board: state, moves, win/draw detection
├── ai.py            # Minimax AI
├── gui.py           # Tkinter window, mode selection, board rendering, theming
├── stats.py         # StatsTracker: persistent JSON statistics
├── theme.py         # Light/dark color palettes (no tkinter import)
├── settings.py      # SettingsStore: persistent user preferences
├── stats.json       # Auto-created at runtime; git-ignored
├── settings.json    # Auto-created at runtime; git-ignored
├── tests/
│   ├── test_game.py     # Board logic tests
│   ├── test_ai.py       # AI behavior tests
│   ├── test_stats.py    # StatsTracker tests
│   ├── test_theme.py    # Palette parity and contrast tests
│   ├── test_settings.py # SettingsStore tests
│   └── test_gui.py      # GUI smoke tests (skipped without a display)
├── docs/
│   ├── PLAN.md           # Development plan (versioned)
│   ├── TIMELINE.md       # Project timeline
│   ├── FEATURE_IDEAS.md  # Backlog of future feature ideas
│   └── SECURITY_REPORT.md # Security vulnerability review
└── README.md
```

## Running the game

The game uses `tkinter`, which ships with the standard CPython installer. The
easiest way to launch it is with [`uv`](https://github.com/astral-sh/uv), which
will fetch a managed Python build automatically:

```bash
uv run --python 3.13 main.py
```

Or, if you have a Python 3 install on your system that includes Tk (e.g. macOS
system Python at `/usr/bin/python3`, or python.org installers):

```bash
python3 main.py
```

> **Note:** Homebrew's default `python@3.14` is built without `_tkinter`. If
> `import tkinter` fails, either use `uv` as shown above, install the
> `python-tk` companion formula, or use a different Python.

## Running the tests

60 unit tests cover board logic, AI behavior (including sweeps proving Hard never loses and Easy can be beaten by optimal play), statistics and settings persistence, and the color palettes. The GUI smoke tests need a display and skip automatically without one; everything else runs headless:

```bash
uv run --python 3.13 -m unittest discover tests -v
# or
python3 -m unittest discover tests -v
```

## How to play

1. Launch the game.
2. Pick a mode from the dropdown:
   - **Human vs Human** — hot-seat play on the same machine
   - **Human vs Computer** — choose whether you play X or O, and select Easy or Hard difficulty
   - **Computer vs Computer** — watch two perfect players draw forever
3. Click any empty cell to place your mark.
4. Hit **New Game** to reset.
5. Running totals for X wins, O wins, and draws are shown below the board and persist between sessions. Click **Reset Stats** to clear them.
6. Tick **Dark** for a dark color scheme. The window repaints immediately and your choice is remembered the next time you launch.

## Architecture notes

- `Board` is a plain class with no UI dependencies, making it trivial to test
  and reuse. The GUI is a thin layer that calls into it.
- `ai.minimax` recurses on copies of the board (`Board.copy()`), so it never
  mutates real game state.
- Easy difficulty uses a `max_depth=2` cap on minimax — the AI sees one full move-pair ahead (enough to take wins and block immediate losses) but cannot find forks or deeper combinations.
- The 3×3 search tree is small enough that no alpha-beta pruning or
  memoization is needed — the implementation is intentionally simple.
- Computer moves are scheduled with `root.after()` so the UI repaints between
  turns and Computer-vs-Computer games animate rather than resolving instantly.
- `StatsTracker` writes `stats.json` atomically (write to a `.tmp` file, then
  rename) so a crash mid-save cannot corrupt the persisted data. `SettingsStore`
  mirrors it for `settings.json`, kept as a separate file so that **Reset Stats**
  cannot wipe the theme preference.
- `theme.py` holds the palettes as plain data and imports no tkinter, so palette
  contrast and light/dark token parity are checked by ordinary unit tests.
- The app forces the **`clam`** ttk theme for both light and dark. macOS's default
  `aqua` theme draws native controls and discards any color set through
  `ttk.Style`, so dark mode is impossible under it; using `clam` for both modes
  also means toggling changes only colors, never widget metrics. The tradeoff is
  that light mode no longer uses native macOS chrome.
- Board cells are `tk.Label` widgets with `<Button-1>` bindings rather than
  `tk.Button`, because classic buttons ignore `-background` on macOS. This is
  what lets the board itself go dark.

## Version history

| Version | What changed |
|---------|-------------|
| v1 | Initial release: Tkinter GUI, minimax AI, three game modes, 16 unit tests |
| v2 | Persistent statistics: X wins / O wins / draws saved to `stats.json`, Reset Stats button, 10 new unit tests |
| v3 | Beatable computer: Easy difficulty (depth-limited minimax) added alongside Hard; difficulty selector in Human vs Computer mode; 5 new unit tests |
| v4 | Bug fix: Reset Stats now also clears the winner message and resets the board |
| v5 | Dark mode: light/dark palettes with a Dark toggle, persisted to `settings.json`; 29 new unit tests |
