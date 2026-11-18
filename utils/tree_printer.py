"""
Readable console printing of the search tree (graded). Must handle
MAX / MIN / CHANCE nodes and show heuristic values at the leaves.
"""

from core.node import Node


def print_tree(root: Node) -> None:
    """Print the whole tree, indented, one node per line."""
    raise NotImplementedError