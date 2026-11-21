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


SYMBOLS = {EMPTY: ".", HUMAN: "H", AI: "A"}

DEFAULT_ROWS = 6
DEFAULT_COLS = 7

DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))

_WINDOWS = {}

class Board:
    def __init__(self, rows: int = DEFAULT_ROWS, cols: int = DEFAULT_COLS):
        """Create an empty board. Constraints: cols >= 7, rows >= 6."""
        self.rows = rows
        self.cols = cols
        self.grid: List[List[int]] = [[EMPTY for _ in range(cols)] for _ in range(rows)]

    def copy(self) -> "Board":
        """Return an independent copy of this board (used by the search)."""
        duplicate = Board(self.rows, self.cols)
        duplicate.grid = [row.copy() for row in self.grid]
        return duplicate

    def is_column_full(self, col: int) -> bool:
        if not 0 <= col < self.cols:
            raise ValueError(f"Column {col} is outside the board")
        return self.grid[0][col] != EMPTY
    
    def valid_moves(self) -> List[int]:
        """Return the list of columns that are not full."""
        return [col for col in range(self.cols) if not self.is_column_full(col)]

    def drop(self, col: int, player: int) -> int:
        """Drop `player`'s disc into `col`. Return the row where it landed."""
        if self.is_column_full(col):
            raise ValueError(f"Column {col} is full")
        for row in range(self.rows - 1, -1, -1):
            if self.grid[row][col] == EMPTY:
                self.grid[row][col] = player
                return row
        raise ValueError(f"Column {col} is full")

    def is_full(self) -> bool:
        """True when no empty cell remains."""
        return all(self.is_column_full(col) for col in range(self.cols))
    
    def count_fours(self, player: int) -> int:
        """Number of connected-fours currently owned by `player`."""
        return sum(
            all(self.grid[row][col] == player for row, col in window)
            for window in get_windows(self.rows, self.cols)
        )

    def utility(self) -> int:
        """Score difference: AI fours minus human fours."""
        return self.count_fours(AI) - self.count_fours(HUMAN)

    def __str__(self) -> str:
        """Readable text version of the board (useful for tree printing)."""
        lines = [" ".join(SYMBOLS[cell] for cell in row) for row in self.grid]
        header = " ".join(str(c % 10) for c in range(self.cols))
        return "\n".join(lines + [header])
    
def get_windows(rows, cols):
    key = (rows, cols)
    if key not in _WINDOWS:
        wins = []
        for r in range(rows):
            for c in range(cols):
                for dr, dc in DIRECTIONS:
                    er, ec = r + 3*dr, c + 3*dc
                    if 0 <= er < rows and 0 <= ec < cols:
                        wins.append(tuple((r + i*dr, c + i*dc) for i in range(4)))
        _WINDOWS[key] = wins
    return _WINDOWS[key]
