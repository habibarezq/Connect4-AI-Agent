"""
Evaluation function used by ALL three algorithms when the search is cut off
at depth K (board not full). It is not a separate algorithm.

Contract:
  - Always scored from the AI's (computer's) perspective.
  - Higher  = computer closer to winning.
  - Lower   = human closer to winning.
  - Should be on a scale consistent with Board.utility() (give completed
    fours a large weight so they dominate the "potential" terms).
"""

from core.board import Board

# TODO: tunable weights go here (score diff, open 3s, open 2s, center, threats)


def evaluate(board: Board) -> float:
    """Return the heuristic value of a non-terminal board."""
    raise NotImplementedError