# Tic Tac Toe (Python + Tkinter) — Development Plan

## Context
Build a tic-tac-toe game from scratch in `/Users/davidkolet-tassara/Desktop/tic_tac_toe` (currently empty). The game uses a Tkinter GUI, supports three modes (two-player local, human vs computer, computer vs computer), ships with an unbeatable minimax AI, and includes unit tests using the standard-library `unittest`.

The architecture separates **pure game logic** (board state, win/draw detection, move validation, AI) from the **UI layer** (Tkinter). This keeps the logic testable without spinning up a window and makes it easy to swap or extend the front-end later.

## File layout

```
tic_tac_toe/
├── main.py          # Entry point — launches the Tkinter GUI
├── game.py          # Board class: state, moves, win/draw detection (no UI)
├── ai.py            # Minimax AI (no UI, no Board mutation)
├── gui.py           # Tkinter window, mode selection, board rendering
└── tests/
    ├── __init__.py
    ├── test_game.py # Tests for Board: moves, wins, draws, validation
    └── test_ai.py   # Tests for AI: blocks wins, takes wins, never loses
```

## Module designs

### `game.py` — `Board`
- 3×3 grid stored as a flat list of 9 cells, each `'X'`, `'O'`, or `' '`.
- `current_player` attribute, starts as `'X'`.
- `make_move(index)` — places the current player's mark at `index`, switches turn. Raises on invalid moves (occupied or out of range).
- `available_moves()` → list of empty indices.
- `winner()` → `'X'`, `'O'`, or `None`. Checks 8 lines (3 rows, 3 cols, 2 diagonals).
- `is_draw()` → `True` if no winner and no empty cells.
- `is_game_over()` → convenience: winner exists or draw.
- `reset()` — clears board, resets `current_player` to `'X'`.
- `copy()` — returns a deep copy (used by AI for lookahead without mutating real state).

### `ai.py` — minimax
- `best_move(board, player)` → index of optimal move for `player`.
- `minimax(board, player, maximizing_player)` → score (+1 win for maximizing player, -1 loss, 0 draw). Recurses over `available_moves()` on a copy of the board.
- For 3×3 the search tree is tiny (<9!), so no need for alpha-beta pruning or memoization — keep it simple.

### `gui.py` — Tkinter UI
- A startup screen (or top control bar) lets the user pick mode: **Human vs Human**, **Human vs Computer**, **Computer vs Computer**, plus which side X/O the human plays in HvC.
- 3×3 grid of `tk.Button` widgets, one per cell. Clicking a cell calls `Board.make_move()` then re-renders.
- Status label below the grid: "X's turn", "O wins!", "Draw", etc.
- "New Game" button to reset.
- For computer turns: schedule the AI move via `root.after(300, ...)` so the UI updates between moves and the human can see what's happening.
- In Computer vs Computer, both turns are scheduled with `after()` so the game animates rather than resolving instantly.

### `main.py`
- Just instantiates the Tk root and the GUI app, then calls `mainloop()`.

## Tests (`unittest`)

### `test_game.py`
- New board is empty, X goes first.
- `make_move` places mark and toggles turn.
- `make_move` on occupied / out-of-range cell raises.
- `winner()` detects each row, each column, both diagonals.
- `is_draw()` returns True for a full board with no winner, False otherwise.
- `copy()` is independent — mutating the copy doesn't affect the original.

### `test_ai.py`
- AI takes an immediate winning move when one exists.
- AI blocks the opponent's immediate winning move.
- AI vs AI from an empty board always ends in a draw (sanity check that minimax is correct).
- AI never loses across a sweep of every legal opening move played by the opponent.

## Verification
1. `cd /Users/davidkolet-tassara/Desktop/tic_tac_toe`
2. Run tests: `python -m unittest discover tests` — all pass.
3. Launch the game: `python main.py`.
4. Manual smoke checks in the GUI:
   - Two-player mode: play a row-win, a column-win, a diagonal-win, and a draw.
   - Human vs Computer: try to beat the AI — should be impossible; best case is a draw.
   - Computer vs Computer: every game ends in a draw.
   - "New Game" resets the board and status label.

## Dependencies
- Python 3.x with `tkinter` (ships with the standard CPython installer on macOS).
- No third-party packages.

## Out of scope
- Score tracking across multiple games.
- Variable board sizes (NxN).
- Network play.
- Persisting games to disk.

---

## Version History

### v1 — Initial implementation
Core game with Tkinter GUI, minimax AI, three game modes (Human vs Human, Human vs Computer, Computer vs Computer), and 16 unit tests covering board logic and AI behavior.
(See original plan above.)

### v2 — Persistent statistics
**Added:** Per-player win/draw tracking that persists across app restarts. Stats are displayed in the GUI at all times and can be reset by the user.

New files:
- `stats.py` — `StatsTracker` class: JSON persistence with atomic writes (write-then-rename), silent fallback to zeros on missing/corrupt file, `record()` / `reset()` / `load()` / `save()` API.
- `tests/test_stats.py` — 10 unit tests for `StatsTracker` (using `tempfile`, no real `stats.json` touched).
- `stats.json` — auto-created at runtime in the project directory; git-ignored.

Changed files:
- `gui.py` — stats bar (row 2) added between the board and status label; Reset Stats button; `_result_recorded` guard prevents double-counting when `_refresh()` is called multiple times on a finished board; status label shifted to row 3.
- `.gitignore` — excludes `stats.json` so user data is not committed.

### v3 — Beatable computer option
**Added:** Easy difficulty for the computer opponent. Easy uses depth-limited minimax (`max_depth=2`), which takes immediate wins and blocks immediate losses but cannot see forks or multi-move combinations — making it beatable with good play. Hard retains the original unbeatable minimax. Difficulty selection is only active in Human vs Computer mode; Computer vs Computer always plays at full strength.

Changed files:
- `ai.py` — `minimax()` gains an optional `max_depth` parameter; `best_move()` gains a `difficulty` parameter (`"easy"` or `"hard"`, default `"hard"`).
- `gui.py` — Difficulty dropdown added to the control bar; enabled only in Human vs Computer mode; `_play_ai_turn()` passes the selected difficulty to `best_move()`.
- `tests/test_ai.py` — 5 new tests: easy takes wins, easy blocks losses, hard is identical to the default, easy is beatable by optimal X, hard is never beaten.

### v4 — Bug fix: Reset Stats clears winner message
**Fixed:** Clicking "Reset Stats" after a game ended with a winner (e.g. "X wins!") left the winner message displayed in the status bar. Reset Stats now starts a new game as well, clearing the board, the status message, and the statistics together.

Changed files:
- `gui.py` — `_reset_stats()` calls `_new_game()` instead of only `_refresh_stats()`, so the board, status label, and stats are all reset together.

### v5 — Dark mode
**Added:** A Dark checkbox next to Reset Stats that switches the window, board, and text to a dark palette. The choice repaints the live window instantly and persists across restarts in `settings.json`.

Two platform constraints shaped the implementation. On macOS the default ttk theme is `aqua`, which draws native controls and **discards** any background/foreground set through `ttk.Style` — so the app now forces the `clam` theme for *both* palettes. Using one theme for both means toggling changes only colors, never widget metrics, so the window does not jump size. The tradeoff is that light mode no longer uses native macOS chrome; the light palette is tuned toward aqua's greys to soften that. Separately, classic `tk.Button` also ignores `-background` on macOS, so the nine board cells became `tk.Label` widgets with `<Button-1>` bindings — the only option that actually renders a dark board. (Tk 9 exposes a native `darkaqua` switch, but it does not exist on the Tk 8.5 shipped with the macOS system Python that `README.md` documents as a supported launcher, so it was not used.)

New files:
- `theme.py` — 13 color tokens in `LIGHT` / `DARK` palettes, plus `palette()` / `toggle()` / `mark_color()`. Imports no tkinter, so it is unit-testable on a headless runner. `palette()` returns a copy and falls back to the default for any unknown name rather than raising.
- `settings.py` — `SettingsStore`, mirroring `StatsTracker` (atomic write-then-rename, validated load, silent fallback). Kept separate from `stats.json` because `StatsTracker.reset()` rebuilds its dict from `_KEYS`, which would have wiped the theme every time the user clicked Reset Stats. Its `save()` swallows write failures, unlike `StatsTracker.save()`, because it runs from a UI callback and losing a cosmetic preference beats crashing the toggle.
- `tests/test_theme.py` — 12 tests: token parity between the palettes, hex-format validation, and WCAG AA contrast (≥ 4.5:1) for text and both marks in both palettes.
- `tests/test_settings.py` — 10 tests mirroring `tests/test_stats.py`.
- `tests/test_gui.py` — 7 display-guarded smoke tests; they skip automatically on the headless CI runner.
- `settings.json` — auto-created at runtime; git-ignored.

Changed files:
- `gui.py` — forces the `clam` ttk theme; new `_apply_theme()` (the single place that paints), `_toggle_theme()`, and `_on_cell_hover()`; board cells are `tk.Label` (`self.buttons` → `self.cells`); `_refresh()` colors each mark via `theme.mark_color()`; `__init__` accepts optional `settings` / `stats` for testing. Also fixes `side_menu` being left enabled at startup in Human vs Human mode, and uses `game.EMPTY` instead of a literal `" "`.
- `.gitignore` — excludes `settings.json`.

Known limitation: the `ttk.OptionMenu` dropdown popups are classic `tk.Menu` widgets rendered by the OS on macOS, so they may stay light even in dark mode. The colors are set regardless, which is correct on Linux and Windows.
