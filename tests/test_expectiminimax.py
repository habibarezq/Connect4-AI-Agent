"""
Member 3 tests (expectiminimax + tree printer). Same PASS/FAIL style as
tests/board_test.py. Run from the project root:

    python -m tests.test_expectiminimax        (or PYTHONPATH=. python tests/test_expectiminimax.py)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.board import Board, AI, HUMAN
from core.chance import landing_distribution
from core.node import NodeType
from core.heuristic import evaluate
from algorithms.expecti_minimax import get_best_move
from utils.tree_printer import print_tree, format_tree


def _check(name, got, expected):
    status = "PASS" if got == expected else "FAIL"
    print(f"[{status}] {name}: got {got!r}, expected {expected!r}")


def tree_is_consistent(n, parent_type=None) -> bool:
    """Every node obeys its value rule; levels alternate MAX-CHANCE-MIN-CHANCE."""
    if n.type is NodeType.CHANCE:
        if parent_type is NodeType.CHANCE: return False
        if abs(sum(c.prob for c in n.children) - 1) > 1e-9: return False
        if abs(n.value - sum(c.prob * c.value for c in n.children)) > 1e-9: return False
    elif n.children:
        f = max if n.type is NodeType.MAX else min
        if n.value != f(c.value for c in n.children): return False
        if any(c.type is not NodeType.CHANCE for c in n.children): return False
    return all(tree_is_consistent(c, n.type) for c in n.children)


def _leaves(n):
    return [n] if not n.children else [l for c in n.children for l in _leaves(c)]


if __name__ == "__main__":
    # --- landing distribution (core/chance.py) ---
    b = Board()
    _check("centre column", landing_distribution(b, 3), [(2, .2), (3, .6), (4, .2)])
    _check("left edge", landing_distribution(b, 0), [(0, .6), (1, .4)])
    _check("right edge", landing_distribution(b, 6), [(5, .4), (6, .6)])
    for _ in range(b.rows):
        b.drop(4, HUMAN)                                  # fill column 4
    _check("full right neighbour", landing_distribution(b, 3), [(2, .4), (3, .6)])
    b = Board()
    for c in (0, 2):
        for _ in range(b.rows): b.drop(c, HUMAN)
    _check("both neighbours full", landing_distribution(b, 1), [(1, 1.0)])

    # --- node counts on an empty 7x6 board ---
    # 7 chance nodes -> 19 landing outcomes (5*3 + 2*2)
    r1 = get_best_move(Board(), 1)
    _check("K=1 nodes", r1.nodes_expanded, 1 + 7 + 19)
    r2 = get_best_move(Board(), 2)
    _check("K=2 nodes", r2.nodes_expanded, 1 + 7 + 19 + 19 * 7 + 19 * 19)

    # --- tree shape and value rules ---
    for K in (1, 2, 3):
        res = get_best_move(Board(), K)
        _check(f"K={K} tree consistent", tree_is_consistent(res.tree), True)
    _check("root is MAX", r2.tree.type, NodeType.MAX)
    _check("root value = best chance child",
           r2.value, max(c.value for c in r2.tree.children))
    _check("move is a valid column", r2.move in Board().valid_moves(), True)
    _check("move matches best child", r2.move,
           next(c.move for c in r2.tree.children if c.value == r2.value))

    # --- leaves: heuristic with to_move, flagged correctly ---
    leaf = _leaves(r1.tree)[0]
    _check("leaf is_leaf", leaf.is_leaf and not leaf.is_terminal, True)
    _check("leaf value = evaluate(board, HUMAN)", leaf.value, evaluate(leaf.board, HUMAN))

    # --- terminal: one empty cell left, so every path ends on a full board ---
    nearly = Board()
    for r in range(nearly.rows):
        for c in range(nearly.cols):
            nearly.grid[r][c] = HUMAN if (r + c) % 2 else AI
    nearly.grid[0][0] = 0
    res = get_best_move(nearly, 3)
    after = nearly.copy(); after.drop(0, AI)              # the only possible move
    _check("terminal leaves flagged", all(l.is_terminal for l in _leaves(res.tree)), True)
    _check("terminal value = utility", res.value, after.utility())

    # --- printer ---
    lines = format_tree(r1.tree)
    _check("printer: 1 line per node", len(lines), r1.nodes_expanded)
    _check("printer: collapsed view", "... " in format_tree(r2.tree, 2)[3], True)

    print("\n--- sample tree (K=1) ---")
    print_tree(r1.tree)
