"""
core/game_state.py  

Single object the GUI parts (start screen, game screen, side panel) all
read from / write to, so they stay in sync.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional

from core.board import Board, HUMAN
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
    rows: int = 6
    cols: int = 7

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


def sample_landing_column(board: Board, chosen_col: int) -> int:
    """
    Expectiminimax mode only: the disc lands in `chosen_col` with p=0.6,
    and in the left/right neighbour with p=0.2 each (0.4 if only one side
    exists / is available). Return the column where it actually lands.
    """
    raise NotImplementedError