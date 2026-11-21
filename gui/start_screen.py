"""Collect and validate settings before creating the game."""

from tkinter import ttk

from core.board import DEFAULT_COLS, DEFAULT_ROWS, Board
from core.game_state import Algorithm, GameState


class StartScreen(ttk.Frame):
    def __init__(self, parent, start_game):
        super().__init__(parent, padding=32)
        self.start_game = start_game
        form = ttk.Frame(self)
        form.place(relx=0.5, rely=0.5, anchor="center")
        ttk.Label(form, text="Connect Four", font=("Segoe UI", 30, "bold")).grid(
            columnspan=2, sticky="w", pady=(0, 5)
        )
        ttk.Label(form, text="Play until the grid is full. Most connected fours wins.").grid(
            row=1, columnspan=2, sticky="w", pady=(0, 24)
        )
        self.algorithm = ttk.Combobox(form, values=[item.value for item in Algorithm], state="readonly")
        self.algorithm.set(Algorithm.MINIMAX.value)
        self.depth = ttk.Entry(form)
        self.depth.insert(0, "4")
        self.rows = ttk.Entry(form)
        self.rows.insert(0, str(DEFAULT_ROWS))
        self.cols = ttk.Entry(form)
        self.cols.insert(0, str(DEFAULT_COLS))
        self.color = ttk.Combobox(form, values=["Amber", "Coral"], state="readonly")
        self.color.set("Amber")
        fields = (("Algorithm", self.algorithm), ("Depth K", self.depth), ("Rows", self.rows),
                  ("Columns", self.cols), ("Your color", self.color))
        for row, (label, field) in enumerate(fields, start=2):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", pady=5)
            field.grid(row=row, column=1, sticky="ew", padx=(18, 0))

        self.error = ttk.Label(form, foreground="#b42318")
        self.error.grid(row=7, columnspan=2, sticky="w", pady=(10, 4))
        ttk.Button(form, text="Start game", command=self.submit).grid(row=8, columnspan=2, sticky="ew")

    def submit(self):
        try:
            depth, rows, cols = (int(field.get()) for field in (self.depth, self.rows, self.cols))
            if depth < 1 or rows < DEFAULT_ROWS or cols < DEFAULT_COLS:
                raise ValueError
        except ValueError:
            self.error.configure(text="Enter whole numbers: K ≥ 1, rows ≥ 6, columns ≥ 7.")
            return
        state = GameState(
            algorithm=Algorithm(self.algorithm.get()), k=depth, rows=rows, cols=cols, board=Board(rows, cols)
        )
        self.start_game(state, self.color.get())
