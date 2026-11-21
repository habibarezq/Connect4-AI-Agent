"""
utils/tree_printer.py
 
Readable console printing of the search tree (graded). Works for ALL three
algorithms: MAX / MIN / CHANCE nodes, heuristic values at the leaves, PRUNED
branches (alpha-beta), and a marker on the best child at every MAX/MIN node.
 
Pure ASCII on purpose: box-drawing characters break on some Windows consoles.
Uses the shared core.node.Node: type, move, value, is_leaf, is_terminal,
pruned, prob, children.
 
Example (expectiminimax, K=1, top of the tree):
 
MAX  ROOT  value=0.05
|-- CHANCE  AI drops col 0  EV=0.00
|   |-- MIN  [p=0.60] lands col 0  h=0.00 (heuristic)
|   `-- MIN  [p=0.40] lands col 1  h=0.00 (heuristic)
|-- CHANCE  AI drops col 3  EV=0.05  <-- best
|   |-- MIN  [p=0.20] lands col 2  h=0.00 (heuristic)
|   |-- MIN  [p=0.60] lands col 3  h=0.09 (heuristic)
|   `-- MIN  [p=0.20] lands col 4  h=0.00 (heuristic)
...
"""
 
import sys
from typing import List, Optional
 
from core.node import Node, NodeType
 
 
def _fmt(v) -> str:
    return "?" if v is None else f"{round(v, 2) + 0.0:.2f}"   # +0.0 turns -0.0 into 0.0
 
 
def _describe(node: Node, parent: Optional[Node], is_best: bool) -> str:
    """One line of text for one node."""
    t = node.type
    if node.pruned:
        return f"{t.value}  col {node.move}  PRUNED"
 
    if parent is None:
        edge = "ROOT"
    elif t is NodeType.CHANCE:
        who = "AI" if parent.type is NodeType.MAX else "HUMAN"
        edge = f"{who} drops col {node.move}"
    elif node.prob is not None:
        edge = f"[p={node.prob:.2f}] lands col {node.move}"
    else:
        edge = f"col {node.move}"
 
    if node.is_terminal:
        val = f"u={_fmt(node.value)} (terminal)"
    elif node.is_leaf:
        val = f"h={_fmt(node.value)} (heuristic)"
    elif t is NodeType.CHANCE:
        val = f"EV={_fmt(node.value)}"
    else:
        val = f"value={_fmt(node.value)}"
 
    line = f"{t.value}  {edge}  {val}"
    if is_best:
        line += "  <-- best"
    return line
 
 
def _count(node: Node) -> int:
    """Number of nodes in the subtree below `node` (excluding node)."""
    return sum(1 + _count(c) for c in node.children)
 
 
def format_tree(root: Node, max_depth: Optional[int] = None) -> List[str]:
    """Return the tree as a list of text lines.
    max_depth = deepest tree LEVEL to show (root is level 0); deeper nodes
    are summarised as '... N more nodes'. None = print everything."""
    lines: List[str] = []
 
    def walk(node: Node, parent: Optional[Node], prefix: str,
             is_last: bool, level: int, is_best: bool) -> None:
        connector = "" if parent is None else ("`-- " if is_last else "|-- ")
        lines.append(prefix + connector + _describe(node, parent, is_best))
        if not node.children:
            return
        child_prefix = prefix + ("" if parent is None else
                                 ("    " if is_last else "|   "))
        if max_depth is not None and level >= max_depth:
            lines.append(f"{child_prefix}`-- ... {_count(node)} more nodes")
            return
 
        # mark the first child that achieves this MAX/MIN node's value
        best_child = None
        if node.type is not NodeType.CHANCE:
            for c in node.children:
                if not c.pruned and c.value == node.value:
                    best_child = c
                    break
        for i, c in enumerate(node.children):
            walk(c, node, child_prefix, i == len(node.children) - 1,
                 level + 1, c is best_child)
 
    walk(root, None, "", True, 0, False)
    return lines
 
 
def print_tree(root: Node, max_depth: Optional[int] = None, file=None) -> None:
    """Print the whole tree, indented, one node per line (to console by default)."""
    out = file or sys.stdout
    for line in format_tree(root, max_depth):
        print(line, file=out)
 
 
def save_tree(root: Node, path: str) -> None:
    """Write the FULL tree to a text file (console may show only top levels)."""
    with open(path, "w", encoding="utf-8") as f:
        print_tree(root, None, f)
 