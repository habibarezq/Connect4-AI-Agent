"""Scoreboard, turn status and the final result."""

from tkinter import ttk

from core.board import HUMAN


def result_text(state):
    if state.human_score == state.ai_score:
        return "Draw"
    return "You win!" if state.human_score > state.ai_score else "Computer wins"


class SidePanel(ttk.Frame):
    def __init__(self, parent, state, human_color, new_game, view_tree):
        super().__init__(parent, padding=(18, 0))
        self.state = state
        ttk.Label(self, text=state.algorithm.value, font=("Segoe UI", 11, "bold")).pack(anchor="w")
        ttk.Label(self, text=f"Depth {state.k}  ·  {state.rows} × {state.cols}").pack(anchor="w")
        ttk.Separator(self).pack(fill="x", pady=16)
        amber, coral = "#795200", "#a52d38"
        human, ai = (amber, coral) if human_color == "Amber" else (coral, amber)
        self.human = ttk.Label(self, foreground=human, font=("Segoe UI", 13, "bold"))
        self.human.pack(anchor="w")
        self.ai = ttk.Label(self, foreground=ai, font=("Segoe UI", 13, "bold"))
        self.ai.pack(anchor="w", pady=(3, 0))
        self.status = ttk.Label(self, wraplength=185, font=("Segoe UI", 12, "bold"))
        self.status.pack(anchor="w", pady=(18, 8))
        self.stats = ttk.Label(self, wraplength=185)
        self.stats.pack(anchor="w")
        self.tree_button = ttk.Button(self, text="View search tree", command=view_tree)
        self.tree_button.pack(anchor="w", pady=(18, 0))
        self.restart = ttk.Button(self, text="New game", command=new_game)
        self.restart.pack(anchor="w", pady=10)
        self.refresh()

    def refresh(self, message=None):
        state = self.state
        self.human.configure(text=f"You  {state.human_score}")
        self.ai.configure(text=f"Computer  {state.ai_score}")
        if state.game_over:
            message = result_text(state)
        turn = "Your turn" if state.current_player == HUMAN else "Computer thinking…"
        self.status.configure(text=message or turn)
        self.tree_button.state(["!disabled"] if state.last_tree is not None else ["disabled"])
        if state.last_time_sec is not None:
            self.stats.configure(text=(
                f"Last AI move\n{state.last_time_sec:.3f} s · {state.last_nodes_expanded:,} nodes"
            ))
