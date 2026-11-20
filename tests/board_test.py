from core.board import *

def _check(name: str, got, expected) -> None:
    """Print PASS/FAIL for one test."""
    status = "PASS" if got == expected else "FAIL"
    print(f"[{status}] {name}: got {got!r}, expected {expected!r}")


def _fill(board: "Board", player: int) -> None:
    """Fill every cell with `player` (writes to the grid directly)."""
    for r in range(board.rows):
        for c in range(board.cols):
            board.grid[r][c] = player


if __name__ == "__main__":
    # --- grid initialisation ---
    b = Board()
    _check("grid height", len(b.grid), 6)
    _check("grid width", len(b.grid[0]), 7)
    b.grid[0][0] = HUMAN
    _check("rows are independent lists", b.grid[1][0], EMPTY)

    # --- drop: stacking and full column ---
    b = Board()
    rows_landed = [b.drop(3, AI) for _ in range(6)]
    _check("drop stacks bottom-up", rows_landed, [5, 4, 3, 2, 1, 0])
    _check("column 3 is full", b.is_column_full(3), True)
    _check("valid_moves skips full column", b.valid_moves(), [0, 1, 2, 4, 5, 6])
    try:
        result = b.drop(3, AI)          # 7th disc
    except ValueError:
        result = "ValueError"
    _check("drop on full column", result in (-1, "ValueError"), True)  # use whichever you chose

    # --- copy independence ---
    b = Board()
    c = b.copy()
    c.drop(0, AI)
    _check("copy is independent", b.grid[5][0], EMPTY)

    # --- is_full ---
    b = Board()
    _check("empty board is not full", b.is_full(), False)
    _fill(b, HUMAN)
    _check("filled board is full", b.is_full(), True)

    # --- count_fours ---
    b = Board()
    _check("empty board, AI", b.count_fours(AI), 0)

    b = Board()
    _fill(b, AI)
    _check("full AI board, AI", b.count_fours(AI), 69)
    _check("full AI board, HUMAN", b.count_fours(HUMAN), 0)

    b = Board()
    for c in range(5):                       # five in a row -> 2 overlapping windows
        b.grid[5][c] = AI
    _check("row of 5", b.count_fours(AI), 2)

    b = Board()
    for r in range(2, 6):                    # vertical four in column 0
        b.grid[r][0] = HUMAN
    _check("vertical four", b.count_fours(HUMAN), 1)

    b = Board()
    for k in range(4):                       # "\" diagonal
        b.grid[k][k] = AI
    _check("down-right diagonal", b.count_fours(AI), 1)

    b = Board()
    for k in range(4):                       # "/" diagonal, touches left edge (col 0)
        b.grid[k][3 - k] = AI
    _check("down-left diagonal", b.count_fours(AI), 1)

    b = Board()
    for c in (5, 6, 0, 1):                   # must NOT wrap around the edge
        b.grid[5][c] = AI
    _check("no wrap-around", b.count_fours(AI), 0)

    b = Board()
    for c in range(3):                       # only three in a row
        b.grid[5][c] = AI
    _check("three is not a four", b.count_fours(AI), 0)

    # --- utility ---
    b = Board()
    _fill(b, AI)
    _check("utility, all AI", b.utility(), 69)
    _fill(b, HUMAN)
    _check("utility, all human", b.utility(), -69)

    # --- __str__ (eyeball this one) ---
    b = Board()
    b.drop(3, AI)
    b.drop(3, HUMAN)
    b.drop(4, AI)
    print(b)