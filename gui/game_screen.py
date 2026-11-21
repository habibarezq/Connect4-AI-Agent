"""Display the board and coordinate animated human and computer turns."""

import tkinter as tk
from queue import Empty, Queue
from threading import Thread
from time import perf_counter
from tkinter import ttk

from algorithms import alphabeta, expecti_minimax, minimax
from core.board import AI, EMPTY, HUMAN
from core.game_state import Algorithm
from gui.side_panel import SidePanel, result_text
from gui.tree_view import TreeView
from utils.tree_printer import print_tree


SEARCH = {
    Algorithm.MINIMAX: minimax.get_best_move,
    Algorithm.ALPHABETA: alphabeta.get_best_move,
    Algorithm.EXPECTIMINIMAX: expecti_minimax.get_best_move,
}


def run_search(search, board, depth, output):
    """Run search and console output away from Tk's event loop."""
    try:
        start = perf_counter()
        result = search(board, depth)
        elapsed = perf_counter() - start
        print(f"\nAI turn | column {result.move} | {elapsed:.3f} s | {result.nodes_expanded:,} nodes")
        print_tree(result.tree)
        output.put((result, elapsed))
    except Exception as error:
        output.put(error)


class GameScreen(ttk.Frame):
    def __init__(self, parent, state, human_color, new_game, play_again):
        super().__init__(parent, padding=18)
        self.state = state
        self.new_game = new_game
        self.play_again = play_again
        self.board = state.board
        amber, coral = "#ffc857", "#fa6b70"
        human, ai = (amber, coral) if human_color == "Amber" else (coral, amber)
        self.colors = {HUMAN: human, AI: ai, EMPTY: "#142a45"}
        self.busy = False
        self.falling = None
        self.geometry = (0, 0, 1)
        self.output = Queue()
        self.callback = None
        self.tree_window = None

        self.panel = SidePanel(self, state, human_color, new_game, self.show_tree)
        self.panel.pack(side="right", fill="y", pady=24)
        self.canvas = tk.Canvas(self, bg="#101c2c", highlightthickness=0, width=1, height=1)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda event: self.draw())
        self.canvas.bind("<Button-1>", self.click)

    def destroy(self):
        if self.callback is not None:
            self.after_cancel(self.callback)
        super().destroy()

    def show_tree(self):
        tree = self.state.last_tree
        if tree is None:
            return
        if self.tree_window is not None and self.tree_window.winfo_exists():
            self.tree_window.set_tree(tree, self.state.algorithm.value)
            self.tree_window.lift()
            return
        self.tree_window = TreeView(
            self, tree, self.state.algorithm.value, on_close=self.close_tree
        )

    def close_tree(self):
        self.tree_window = None

    def draw(self):
        canvas, board = self.canvas, self.board
        width, height = canvas.winfo_width(), canvas.winfo_height()
        cell = min(max(1, width - 24) / board.cols, max(1, height - 48) / board.rows)
        left = (width - cell * board.cols) / 2
        top = (height - cell * board.rows) / 2
        self.geometry = left, top, cell
        canvas.delete("all")
        canvas.create_rectangle(left, top, left + board.cols * cell, top + board.rows * cell,
                                fill="#315e92", width=0)
        for col in range(board.cols):
            if cell >= 16:
                canvas.create_text(left + (col + 0.5) * cell, top - 12, text=str(col + 1), fill="#c2d3e8")
            for row in range(board.rows):
                player = board.grid[row][col]
                if self.falling is not None and (row, col) == self.falling[:2]:
                    player = EMPTY
                self.disc(row, col, player)
        if self.falling is not None:
            _, col, player, position = self.falling
            self.disc(position, col, player)

    def disc(self, row, col, player):
        left, top, cell = self.geometry
        x, y = left + (col + 0.5) * cell, top + (row + 0.5) * cell
        radius = cell * 0.39
        self.canvas.create_oval(x - radius, y - radius, x + radius, y + radius,
                                fill=self.colors[player], width=0)

    def click(self, event):
        if self.busy or self.state.game_over or self.state.current_player != HUMAN:
            return
        left, top, cell = self.geometry
        col = int((event.x - left) // cell)
        if top - 24 <= event.y < top + self.board.rows * cell and col in self.board.valid_moves():
            self.play(col)

    def play(self, chosen):
        player = self.state.current_player
        row, landed = self.state.play(chosen)
        self.busy = True
        self.panel.restart.state(["disabled"])
        start = perf_counter()

        def animate():
            self.callback = None
            progress = min(1.0, (perf_counter() - start) / 0.28)
            self.falling = (row, landed, player, -1 + (row + 1) * progress**2)
            if progress < 1:
                self.draw()
                self.callback = self.after(16, animate)
                return
            self.falling = None
            self.draw()
            if self.state.game_over:
                self.panel.refresh()
                self.show_result()
            elif self.state.current_player == HUMAN:
                self.busy = False
                self.panel.restart.state(["!disabled"])
                message = "Your turn"
                if chosen != landed:
                    message = f"Computer aimed at {chosen + 1}, landed in {landed + 1}.\nYour turn"
                self.panel.refresh(message)
            else:
                message = "Computer thinking…"
                if chosen != landed:
                    message = f"You aimed at {chosen + 1}, landed in {landed + 1}.\n{message}"
                self.panel.refresh(message)
                self.start_search()

        animate()

    def show_result(self):
        dialog = tk.Toplevel(self)
        dialog.title("Game over")
        dialog.transient(self.winfo_toplevel())
        dialog.resizable(False, False)
        body = ttk.Frame(dialog, padding=24)
        body.pack()
        ttk.Label(body, text=result_text(self.state), font=("Segoe UI", 18, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w"
        )
        ttk.Label(body, text=f"You {self.state.human_score}   ·   Computer {self.state.ai_score}").grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(6, 18)
        )

        def finish(action):
            dialog.destroy()
            action()

        again = ttk.Button(body, text="Play again", command=lambda: finish(self.play_again))
        again.grid(row=2, column=0, padx=(0, 8))
        ttk.Button(body, text="Back to home", command=lambda: finish(self.new_game)).grid(row=2, column=1)
        dialog.protocol("WM_DELETE_WINDOW", lambda: finish(self.new_game))
        dialog.bind("<Escape>", lambda event: finish(self.new_game))
        dialog.wait_visibility()
        dialog.grab_set()
        again.focus_set()

    def start_search(self):
        state = self.state
        Thread(target=run_search, args=(SEARCH[state.algorithm], self.board.copy(), state.k, self.output),
               daemon=True).start()
        self.callback = self.after(25, self.poll_search)

    def poll_search(self):
        self.callback = None
        try:
            response = self.output.get_nowait()
        except Empty:
            self.callback = self.after(25, self.poll_search)
            return
        if isinstance(response, Exception):
            self.panel.refresh(f"Computer search failed.\n{response}")
            self.panel.restart.state(["!disabled"])
            return
        result, elapsed = response
        self.state.last_move = result.move
        self.state.last_time_sec = elapsed
        self.state.last_nodes_expanded = result.nodes_expanded
        self.state.last_tree = result.tree
        if self.tree_window is not None and self.tree_window.winfo_exists():
            self.tree_window.set_tree(result.tree, self.state.algorithm.value)
        self.play(result.move)
