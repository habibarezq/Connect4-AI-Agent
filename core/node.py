"""
core/node.py  (used by all algos+ tree printer )

One node structure shared by all three algorithms so a single tree printer
and a single GUI tree view work for everything.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, NamedTuple, Optional
from core.board import Board

class NodeType(Enum):
    MAX = "MAX"        # computer's turn
    MIN = "MIN"        # human's turn
    CHANCE = "CHANCE"  # expectiminimax chance level


@dataclass
class Node:
    type: NodeType                   # MAX / MIN / CHANCE
    board: Board                     # position at this node
    value: float = 0.0               # heuristic at leaves, backed-up value elsewhere
    move: Optional[int] = None       # column played to REACH this node (None at root)
    is_leaf: bool = False            # True if cut off by depth or full board
    is_terminal: bool = False  # True only when the board is full
    pruned: bool = False             # True for a branch skipped by alpha-beta
    prob: Optional[float] = None     # expectiminimax only: probability of the edge
                                     # from a CHANCE parent to this node
    children: List["Node"] = field(default_factory=list)


class SearchResult(NamedTuple):
    """What every algorithm's get_best_move returns."""
    move: int              # chosen column
    value: float           # value of the root
    tree: Node             # root of the search tree
    nodes_expanded: int    # counter for the report