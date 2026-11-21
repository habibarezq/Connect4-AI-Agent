"""
core/game_state.py  

Single object the GUI parts (start screen, game screen, side panel) all
read from / write to, so they stay in sync.
"""

from dataclasses import dataclass
from enum import Enum
from random import choices
from typing import Optional

from core.board import AI, HUMAN, DEFAULT_COLS, DEFAULT_ROWS, Board
from core.chance import landing_distribution
from core.node import Node


class Algorithm(Enum):
    MINIMAX = "Minimax"
    ALPHABETA = "Minimax with Alpha-Beta"
    EXPECTIMINIMAX = "Expectiminimax"


@dataclass
class GameState:
    # --- settings chosen on the start screen  ---
    algorithm: Algorithm = Algorithm.MINIMAX
    k: int = 4
    rows: int = DEFAULT_ROWS
    cols: int = DEFAULT_COLS

    # --- live game data ---
    board: Optional[Board] = None
    current_player: int = HUMAN
    human_score: int = 0
    ai_score: int = 0
    game_over: bool = False

    # --- last AI move info (shown by the side panel) ---
    last_move: Optional[int] = None
    last_time_sec: Optional[float] = None
    last_nodes_expanded: Optional[int] = None
    last_tree: Optional[Node] = None

    def play(self, chosen_col: int) -> tuple[int, int]:
        """Play the current player's move and return the actual row and column."""
        if self.board is None or self.game_over:
            raise ValueError("There is no active game")
        if chosen_col not in self.board.valid_moves():
            raise ValueError(f"Column {chosen_col} is unavailable")

        col = chosen_col
        if self.algorithm is Algorithm.EXPECTIMINIMAX:
            col = sample_landing_column(self.board, chosen_col)
        row = self.board.drop(col, self.current_player)
        self.human_score = self.board.count_fours(HUMAN)
        self.ai_score = self.board.count_fours(AI)
        self.game_over = self.board.is_full()
        self.current_player = AI if self.current_player == HUMAN else HUMAN
        return row, col


def sample_landing_column(board: Board, chosen_col: int) -> int:
    """
    Expectiminimax mode only: the disc lands in `chosen_col` with p=0.6,
    and in the left/right neighbour with p=0.2 each (0.4 if only one side
    exists / is available). Return the column where it actually lands.
    """
    if chosen_col not in board.valid_moves():
        raise ValueError(f"Column {chosen_col} is unavailable")
    columns, probabilities = zip(*landing_distribution(board, chosen_col))
    return choices(columns, weights=probabilities, k=1)[0]
