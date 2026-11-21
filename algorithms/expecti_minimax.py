"""
algorithms/expecti_minimax.py
 
Expectiminimax with a depth cutoff K.
 
Level order (one "ply" = MAX/MIN decision + the chance event after it):
 
    MAX (AI picks a column)
      -> CHANCE (disc may slip left/right: 0.2 / 0.6 / 0.2)
           -> MIN (human picks a column)
                -> CHANCE
                     -> MAX ...
 
Value rules
    MAX    = max  of its CHANCE children
    MIN    = min  of its CHANCE children
    CHANCE = sum( probability * value of the resulting state )
    Terminal (board full) -> Board.utility()      (AI fours - human fours)
    Depth cutoff (K moves) -> heuristic.evaluate() (AI perspective)
 
Depth counting: like minimax/alphabeta, `depth` counts DOWN from K to 0 and
only MAX/MIN levels consume it. Chance nodes are free, so K=2 means
"AI move, human move, then evaluate".
No alpha-beta here: a chance node's value needs ALL its children.
 
Conventions shared with algorithms/alphabeta.py:
  - Node.move = column played to REACH the node. For a CHANCE node that is
    the column the player CHOSE; for the node below it, the column where the
    disc actually LANDED (with Node.prob = probability of that outcome).
  - evaluate(board, to_move) is told who is to move at the leaf.
  - Ties between equal root values -> leftmost column (strict '>').
  - nodes_expanded counts every node created, chance nodes included.
 
SHARED INTERFACE: get_best_move(board, K) -> SearchResult
"""
 
import math
 
from core.board import Board, AI, HUMAN
from core.chance import landing_distribution
from core.heuristic import evaluate
from core.node import Node, NodeType, SearchResult
 
 
def get_best_move(board: Board, K: int) -> SearchResult:
    """Search from the current position (computer to move) down to depth K.
    Returns SearchResult(move, value, tree, nodes_expanded)."""
    K = max(1, K)                       # K = 0 would give a root with no children
    stats = {"nodes": 0}
    value, tree = _decision(board, NodeType.MAX, K, stats)
 
    # best move = the CHANCE child of the root with the highest expected value
    best_col, best_val = None, -math.inf
    for chance in tree.children:
        if chance.value > best_val:
            best_col, best_val = chance.move, chance.value
    return SearchResult(best_col, value, tree, stats["nodes"])
 
 
def _decision(board: Board, node_type: NodeType, depth: int, stats: dict):
    """MAX (AI) or MIN (human) node. Returns (value, Node)."""
    stats["nodes"] += 1
    is_max = node_type is NodeType.MAX
    player = AI if is_max else HUMAN
 
    # 1) terminal: board full -> exact utility
    if board.is_full():
        value = board.utility()
        return value, Node(node_type, board, value, is_leaf=True, is_terminal=True)
    # 2) cutoff: K moves made -> heuristic (told who is to move, as in alphabeta)
    if depth == 0:
        value = evaluate(board, player)
        return value, Node(node_type, board, value, is_leaf=True)
 
    # 3) expand: one CHANCE child per column the player may choose
    next_type = NodeType.MIN if is_max else NodeType.MAX
    children = []
    best = -math.inf if is_max else math.inf
    for col in board.valid_moves():
        val, child = _chance(board, col, player, next_type, depth, stats)
        child.move = col                # column the player CHOSE
        children.append(child)
        best = max(best, val) if is_max else min(best, val)
 
    return best, Node(node_type, board, best, children=children)
 
 
def _chance(board: Board, col: int, player: int, next_type: NodeType,
            depth: int, stats: dict):
    """`player` chose `col`; the disc lands in col-1 / col / col+1 with the
    probabilities from landing_distribution. Value = expected value."""
    stats["nodes"] += 1
    children = []
    expected = 0.0
    for landing_col, p in landing_distribution(board, col):
        child_board = board.copy()
        child_board.drop(landing_col, player)
        val, child = _decision(child_board, next_type, depth - 1, stats)
        child.move = landing_col        # column where the disc LANDED
        child.prob = p
        children.append(child)
        expected += p * val
    expected = round(expected, 9)       # strip float noise (e.g. -3e-18) so equal
                                        # expectations tie exactly and never print "-0.00"
    # the CHANCE node's board is the position BEFORE the drop (shared reference)
    return expected, Node(NodeType.CHANCE, board, expected, children=children)
 