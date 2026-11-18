"""
core/board.py 

Shared board representation. EVERYONE codes against these conventions.

Conventions (agree on these before coding):
  - grid[row][col], row 0 is the TOP row, row (rows - 1) is the BOTTOM row.
  - Cell values: EMPTY = 0, HUMAN = 1, AI = 2.
  - Columns are 0-indexed, left to right.
  - A "connected-four" is every window of 4 consecutive same-player cells
    (horizontal, vertical, both diagonals). Overlapping windows each count.
"""

from typing import List

EMPTY = 0
HUMAN = 1
AI = 2

DEFAULT_ROWS = 6
DEFAULT_COLS = 7


class Board:
    def __init__(self, rows: int = DEFAULT_ROWS, cols: int = DEFAULT_COLS):
        """Create an empty board. Constraints: cols >= 7, rows >= 6."""
        self.rows = rows
        self.cols = cols
        self.grid: List[List[int]] = []  # TODO: initialise to all EMPTY

    def copy(self) -> "Board":
        """Return an independent copy of this board (used by the search)."""
        raise NotImplementedError

    def valid_moves(self) -> List[int]:
        """Return the list of columns that are not full."""
        raise NotImplementedError

    def drop(self, col: int, player: int) -> int:
        """Drop `player`'s disc into `col`. Return the row where it landed."""
        raise NotImplementedError

    def is_full(self) -> bool:
        """True when no empty cell remains (the only terminal state)."""
        raise NotImplementedError

    def count_fours(self, player: int) -> int:
        """Number of connected-fours currently owned by `player`."""
        raise NotImplementedError

    def utility(self) -> int:
        """Terminal value: AI fours - human fours."""
        raise NotImplementedError

    def __str__(self) -> str:
        """Readable text version of the board (useful for tree printing)."""
        raise NotImplementedError