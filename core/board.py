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

from typing import List, Optional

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

    def is_column_full(self,c):
        if self.grid[0][c] ==EMPTY:
            return False
        return True
    
    def valid_moves(self) -> List[int]:
        """Return the list of columns that are not full."""
        valid_cols=[]
        for j in range(self.cols):
            if not self.is_column_full(j):
                valid_cols.append(j)
        return valid_cols

    def drop(self, col: int, player: int) -> Optional[int]:
        """Drop `player`'s disc into `col`. Return the row where it landed."""
        if self.is_column_full(col):
            raise ValueError(f"Column {col} is full")
        for i in range(self.rows-1,-1,-1):
            if self.grid[i][col] == EMPTY:
                self.grid[i][col]=player
                return i

    def is_full(self) -> bool:
        """True when no empty cell remains (the only terminal state)."""
        for j in range(self.cols):
            if not self.is_column_full(j):
                return False
        return True
    
    def count_fours(self, player: int) -> int:
        """Number of connected-fours currently owned by `player`."""
        count=0
        for i in range(self.rows-1,-1,-1):
            for j in range(self.cols):
                for dr , dc in DIRECTIONS:
                    end=(i+3*dr,j+3*dc)
                    if not (0 <= end[0] < self.rows and 0 <= end[1] < self.cols):
                        continue
                    for k in range(4):
                        if self.grid[i+k*dr][j+k*dc]!=player:
                            break
                    else:
                        count+=1
        return count
    def utility(self) -> int:
        """Terminal value: AI fours - human fours."""
        return self.count_fours(AI)-self.count_fours(HUMAN)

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