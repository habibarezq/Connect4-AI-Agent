"""
algorithms/expectiminimax.py  (owner: Member 3)

Expectiminimax.
Level order: MAX -> CHANCE -> MIN -> CHANCE ... (confirm order with TA)

SHARED INTERFACE: every algorithm file must expose exactly this function,
so the GUI and the benchmark script can swap algorithms freely.
"""

from core.board import Board
from core.node import SearchResult


def get_best_move(board: Board, K: int) -> SearchResult:
    """
    Run the search from the current position (computer to move) down to
    depth K, calling core.heuristic.evaluate() at the cutoff and
    Board.utility() on full boards.

    Returns SearchResult(move, value, tree, nodes_expanded).
    """
    raise NotImplementedError