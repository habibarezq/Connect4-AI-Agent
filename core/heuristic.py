"""core/heuristic.py

evaluate(board, to_move=None) -> float, positive when the AI is better.

The heuristic is a weighted sum of signed feature counts (AI minus human),
in "four-units" so it is consistent with Board.utility().

  features(board, to_move)  -> dict of signed counts (used for learning)
  make_evaluator(weights)   -> evaluate function with those weights baked in
"""
from core.board import Board, EMPTY, HUMAN, AI, get_windows

FEATURE_NAMES = ("four", "three", "two", "center", "playable", "to_move")

DEFAULT_WEIGHTS = {
    "four": 1.0,      # banked fours (matches utility scale)
    "three": 0.49,    # open three
    "two": 0.22,      # open two
    "center":  0.09,   # per disc in the center column
    "playable": -0.38, # extra for a three whose empty cell is playable now
    "to_move": 0.55,    # extra for a playable three owned by the side to move
}

def _playable(grid, r, c):
    return r == len(grid) - 1 or grid[r + 1][c] != EMPTY


def features(board: Board, to_move=None) -> dict:
    grid = board.grid
    rows, cols = len(grid), len(grid[0])
    f = dict.fromkeys(FEATURE_NAMES, 0)

    for cells in get_windows(rows, cols):
        a = h = 0
        empty_cell = None
        for r, c in cells:
            v = grid[r][c]
            if v == AI:
                a += 1
            elif v == HUMAN:
                h += 1
            else:
                empty_cell = (r, c)
        if a and h:
            continue                          # dead window
        if a == 4:
            f["four"] += 1
        elif h == 4:
            f["four"] -= 1
        elif a == 3:
            f["three"] += 1
            if empty_cell is not None and _playable(grid, *empty_cell):
                f["playable"] += 1
                if to_move == AI:
                    f["to_move"] += 1
        elif h == 3:
            f["three"] -= 1
            if empty_cell is not None and _playable(grid, *empty_cell):
                f["playable"] -= 1
                if to_move == HUMAN:
                    f["to_move"] -= 1
        elif a == 2:
            f["two"] += 1
        elif h == 2:
            f["two"] -= 1

    mid = cols // 2
    for r in range(rows):
        if grid[r][mid] == AI:
            f["center"] += 1
        elif grid[r][mid] == HUMAN:
            f["center"] -= 1
    return f


def make_evaluator(w=DEFAULT_WEIGHTS):
    def evaluate(board: Board, to_move=None) -> float:
        f = features(board, to_move)
        return round(sum(w[k] * f[k] for k in FEATURE_NAMES), 2)
    return evaluate


evaluate = make_evaluator()