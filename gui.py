import tkinter as tk
from tkinter import ttk

import theme
from game import Board, EMPTY
from ai import best_move
from settings import SettingsStore
from stats import StatsTracker

MODE_HVH = "Human vs Human"
MODE_HVC = "Human vs Computer"
MODE_CVC = "Computer vs Computer"
MODES = (MODE_HVH, MODE_HVC, MODE_CVC)

AI_DELAY_MS = 350

CELL_FONT = ("Helvetica", 28, "bold")


class TicTacToeApp:
    def __init__(self, root, settings=None, stats=None):
        self.root = root
        self.root.title("Tic Tac Toe")
        self.root.resizable(False, False)

        self.board = Board()
        self.mode_var = tk.StringVar(value=MODE_HVH)
        self.human_side_var = tk.StringVar(value="X")
        self.difficulty_var = tk.StringVar(value="Hard")
        self.status_var = tk.StringVar(value="X's turn")
        self._pending_after = None
        self._stats = stats or StatsTracker()
        self._stats.load()
        self._result_recorded = False

        self._settings = settings or SettingsStore()
        self._settings.load()
        self.dark_var = tk.BooleanVar(value=self._settings.theme == theme.DARK_NAME)
        self._palette = theme.palette(self._settings.theme)

        # The native "aqua" theme draws macOS controls and discards any colors set
        # through ttk.Style, so dark mode is impossible under it. "clam" honours
        # them on every platform, and is used for both themes so that toggling
        # only changes colors and never widget metrics.
        self._style = ttk.Style(self.root)
        try:
            self._style.theme_use("clam")
        except tk.TclError:
            pass

        self._build_controls()
        self._build_board()
        self._build_stats()
        self._build_status()
        self._apply_theme()

    def _build_controls(self):
        controls = ttk.Frame(self.root, padding=(10, 10, 10, 0))
        controls.grid(row=0, column=0, sticky="ew")

        ttk.Label(controls, text="Mode:").grid(row=0, column=0, sticky="w")
        self.mode_menu = ttk.OptionMenu(
            controls, self.mode_var, MODE_HVH, *MODES, command=lambda _=None: self._on_mode_change()
        )
        self.mode_menu.grid(row=0, column=1, padx=(4, 12), sticky="w")

        ttk.Label(controls, text="Human plays:").grid(row=0, column=2, sticky="w")
        self.side_menu = ttk.OptionMenu(
            controls, self.human_side_var, "X", "X", "O", command=lambda _=None: self._new_game()
        )
        self.side_menu.grid(row=0, column=3, padx=(4, 12), sticky="w")

        ttk.Label(controls, text="Difficulty:").grid(row=0, column=4, sticky="w")
        self.difficulty_menu = ttk.OptionMenu(
            controls, self.difficulty_var, "Hard", "Easy", "Hard",
            command=lambda _=None: self._new_game()
        )
        self.difficulty_menu.grid(row=0, column=5, padx=(4, 12), sticky="w")
        self.difficulty_menu.configure(state="disabled")
        self.side_menu.configure(state="disabled")

        ttk.Button(controls, text="New Game", command=self._new_game).grid(row=0, column=6, sticky="e")

        self._option_menus = (self.mode_menu, self.side_menu, self.difficulty_menu)

    def _build_board(self):
        frame = ttk.Frame(self.root, padding=10)
        frame.grid(row=1, column=0)
        self.cells = []
        for i in range(9):
            # A tk.Label, not a tk.Button: classic buttons ignore -background on
            # macOS, so the board could never go dark.
            cell = tk.Label(
                frame,
                text=EMPTY,
                width=4,
                height=2,
                font=CELL_FONT,
                borderwidth=0,
                highlightthickness=1,
                cursor="hand2",
            )
            cell.grid(row=i // 3, column=i % 3, padx=2, pady=2)
            cell.bind("<Button-1>", lambda _event, idx=i: self._on_cell_click(idx))
            cell.bind("<Enter>", lambda _event, idx=i: self._on_cell_hover(idx, True))
            cell.bind("<Leave>", lambda _event, idx=i: self._on_cell_hover(idx, False))
            self.cells.append(cell)

    def _build_stats(self):
        frame = ttk.Frame(self.root, padding=(10, 0))
        frame.grid(row=2, column=0, sticky="ew")
        self._stats_var = tk.StringVar()
        ttk.Label(frame, textvariable=self._stats_var).pack(side="left")
        ttk.Button(frame, text="Reset Stats", command=self._reset_stats).pack(side="right")
        ttk.Checkbutton(
            frame, text="Dark", variable=self.dark_var, command=self._toggle_theme
        ).pack(side="right", padx=(0, 12))

    def _build_status(self):
        status = ttk.Label(self.root, textvariable=self.status_var, padding=(10, 0, 10, 10))
        status.grid(row=3, column=0, sticky="ew")

    def _theme_name(self):
        return theme.DARK_NAME if self.dark_var.get() else theme.LIGHT_NAME

    def _apply_theme(self):
        p = self._palette = theme.palette(self._theme_name())
        self.root.configure(bg=p["window_bg"])

        self._style.configure("TFrame", background=p["window_bg"])
        self._style.configure("TLabel", background=p["window_bg"], foreground=p["text_fg"])

        for name in ("TButton", "TMenubutton"):
            self._style.configure(
                name,
                background=p["control_bg"],
                foreground=p["text_fg"],
                bordercolor=p["cell_border"],
                lightcolor=p["control_bg"],
                darkcolor=p["control_bg"],
                arrowcolor=p["text_fg"],
            )
            # Without an explicit disabled foreground, clam's default light grey
            # is invisible on a dark surface and the two disabled dropdowns vanish.
            self._style.map(
                name,
                background=[("disabled", p["window_bg"]), ("active", p["control_active_bg"])],
                foreground=[("disabled", p["disabled_fg"])],
                arrowcolor=[("disabled", p["disabled_fg"])],
            )

        self._style.configure(
            "TCheckbutton",
            background=p["window_bg"],
            foreground=p["text_fg"],
            indicatorbackground=p["cell_bg"],
            indicatorforeground=p["text_fg"],
            bordercolor=p["cell_border"],
            lightcolor=p["control_bg"],
            darkcolor=p["control_bg"],
        )
        self._style.map(
            "TCheckbutton",
            background=[("active", p["window_bg"])],
            foreground=[("disabled", p["disabled_fg"])],
            indicatorbackground=[("disabled", p["window_bg"]), ("active", p["cell_hover_bg"])],
        )

        # Dropdown popups are classic tk.Menu widgets, untouched by ttk styles.
        # macOS may still render them natively; this is correct elsewhere.
        for option_menu in self._option_menus:
            self.root.nametowidget(option_menu.cget("menu")).configure(
                bg=p["menu_bg"],
                fg=p["menu_fg"],
                activebackground=p["control_active_bg"],
                activeforeground=p["text_fg"],
            )

        for cell in self.cells:
            cell.configure(
                highlightbackground=p["cell_border"], highlightcolor=p["cell_border"]
            )

        self._refresh()

    def _toggle_theme(self):
        self._settings.set_theme(self._theme_name())
        self._apply_theme()

    def _on_cell_hover(self, index, entering):
        playable = (
            entering
            and self.board.cells[index] == EMPTY
            and not self.board.is_game_over()
            and not self._is_ai_turn()
        )
        # Read the palette live, so toggling while the pointer rests on a cell
        # does not leave that cell stuck in the old theme.
        self.cells[index].configure(
            bg=self._palette["cell_hover_bg"] if playable else self._palette["cell_bg"]
        )

    def _on_mode_change(self):
        if self.mode_var.get() == MODE_HVC:
            self.side_menu.configure(state="normal")
            self.difficulty_menu.configure(state="normal")
        else:
            self.side_menu.configure(state="disabled")
            self.difficulty_menu.configure(state="disabled")
        self._new_game()

    def _reset_stats(self):
        self._result_recorded = False
        self._stats.reset()
        self._new_game()

    def _new_game(self):
        self._result_recorded = False
        if self._pending_after is not None:
            self.root.after_cancel(self._pending_after)
            self._pending_after = None
        self.board.reset()
        self._refresh()
        self._maybe_schedule_ai()

    def _on_cell_click(self, index):
        if self.board.is_game_over():
            return
        if self._is_ai_turn():
            return
        if self.board.cells[index] != EMPTY:
            return
        self.board.make_move(index)
        self._refresh()
        self._maybe_schedule_ai()

    def _is_ai_turn(self):
        mode = self.mode_var.get()
        if mode == MODE_HVH:
            return False
        if mode == MODE_CVC:
            return True
        return self.board.current_player != self.human_side_var.get()

    def _maybe_schedule_ai(self):
        if self.board.is_game_over():
            return
        if self._is_ai_turn():
            self._pending_after = self.root.after(AI_DELAY_MS, self._play_ai_turn)

    def _play_ai_turn(self):
        self._pending_after = None
        if self.board.is_game_over():
            return
        if not self._is_ai_turn():
            return
        difficulty = (
            self.difficulty_var.get().lower()
            if self.mode_var.get() == MODE_HVC
            else "hard"
        )
        move = best_move(self.board, self.board.current_player, difficulty)
        self.board.make_move(move)
        self._refresh()
        self._maybe_schedule_ai()

    def _refresh_stats(self):
        s = self._stats
        self._stats_var.set(f"X wins: {s.x_wins}   O wins: {s.o_wins}   Draws: {s.draws}")

    def _refresh(self):
        for i, cell in enumerate(self.cells):
            mark = self.board.cells[i]
            cell.configure(
                text=mark,
                fg=theme.mark_color(self._palette, mark),
                bg=self._palette["cell_bg"],
            )
        winner = self.board.winner()
        if winner is not None:
            self.status_var.set(f"{winner} wins!")
        elif self.board.is_draw():
            self.status_var.set("Draw")
        else:
            self.status_var.set(f"{self.board.current_player}'s turn")
        if self.board.is_game_over() and not self._result_recorded:
            self._stats.record(winner if winner else "draw")
            self._result_recorded = True
        self._refresh_stats()
