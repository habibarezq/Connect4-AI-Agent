"""
core/chance.py

SINGLE source of truth for the "where does the disc really land" rule.
Used by:
  - algorithms/expecti_minimax.py  (to build the CHANCE nodes)
  - core/game_state.py             (sample_landing_column, the real game)
so the AI's model of the world and the real game can never disagree.

Rule (from the assignment):
  - chosen column            : 0.6
  - left neighbour available : 0.2   (right neighbour likewise)
  - only ONE side available  : that side gets 0.4
  - no side available        : chosen column gets 1.0 (our assumption)
A neighbour is "available" if it exists on the board and is not full.
"""

from typing import List, Tuple

from core.board import Board

P_CHOSEN = 0.6
P_BOTH_SIDES = 0.2   # each side, when both sides are available
P_ONE_SIDE = 0.4     # the only available side


def landing_distribution(board: Board, col: int) -> List[Tuple[int, float]]:
    """Return [(landing_column, probability), ...] sorted left -> right.
    Probabilities always sum to 1."""
    valid = set(board.valid_moves())
    sides = [c for c in (col - 1, col + 1) if c in valid]

    if len(sides) == 2:
        dist = [(col - 1, P_BOTH_SIDES), (col, P_CHOSEN), (col + 1, P_BOTH_SIDES)]
    elif len(sides) == 1:
        dist = [(col, P_CHOSEN), (sides[0], P_ONE_SIDE)]
    else:
        dist = [(col, 1.0)]
    return sorted(dist)
