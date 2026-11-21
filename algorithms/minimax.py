"""
algorithms/minimax.py  

Minimax without pruning.
Level order: MAX -> MIN -> MAX ...

SHARED INTERFACE: every algorithm file must expose exactly this function,
so the GUI and the benchmark script can swap algorithms freely.
"""

from core.board import AI, HUMAN, Board
from core.heuristic import evaluate
from core.node import Node, NodeType, SearchResult


def get_best_move(board: Board, K: int) -> SearchResult:
    """
    Run the search from the current position (computer to move) down to
    depth K, calling core.heuristic.evaluate() at the cutoff and
    Board.utility() on full boards.

    Returns SearchResult(move, value, tree, nodes_expanded).
    """
    tree, nodes = _search(board, max(0, K), AI)
    # valid_moves is ordered left to right, so max keeps the leftmost tie.
    best = max(tree.children, key=lambda child: child.value, default=None)
    return SearchResult(best.move if best else None, tree.value, tree, nodes)


def _search(board: Board, depth: int, player: int) -> tuple[Node, int]:
    maximizing = player == AI
    node = Node(NodeType.MAX if maximizing else NodeType.MIN, board)
    node.is_terminal = board.is_full()
    node.is_leaf = node.is_terminal or depth == 0
    if node.is_leaf:
        node.value = board.utility() if node.is_terminal else evaluate(board, player)
        return node, 1

    nodes = 1
    next_player = HUMAN if maximizing else AI
    for col in board.valid_moves():
        position = board.copy()
        position.drop(col, player)
        child, visited = _search(position, depth - 1, next_player)
        child.move = col
        node.children.append(child)
        nodes += visited

    choose = max if maximizing else min
    node.value = choose(child.value for child in node.children)
    return node, nodes
