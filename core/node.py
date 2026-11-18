"""
core/node.py  (used by all algos+ tree printer )

One node structure shared by all three algorithms so a single tree printer
and a single GUI tree view work for everything.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, NamedTuple, Optional


class NodeType(Enum):
    MAX = "MAX"        # computer's turn
    MIN = "MIN"        # human's turn
    CHANCE = "CHANCE"  # expectiminimax chance level


@dataclass
class Node:
    node_type: NodeType
    move: Optional[int] = None            # column that led to this node (None for root)
    value: Optional[float] = None         # backed-up value (or heuristic/utility at leaves)
    depth: int = 0                        # 0 at the root
    is_leaf: bool = False                 # True if cut off at depth K or board full
    is_terminal: bool = False             # True if board full (utility, not heuristic)
    probability: Optional[float] = None   # for children of CHANCE nodes (0.6 / 0.2 / 0.4)
    pruned: bool = False                  # alpha-beta: True if this branch was cut
    alpha: Optional[float] = None         # alpha-beta only (for printing)
    beta: Optional[float] = None          # alpha-beta only (for printing)
    children: List["Node"] = field(default_factory=list)


class SearchResult(NamedTuple):
    """What every algorithm's get_best_move returns."""
    move: int              # chosen column
    value: float           # value of the root
    tree: Node             # root of the search tree
    nodes_expanded: int    # counter for the report