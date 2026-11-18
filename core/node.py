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
    ## parameters for each node
    ...


class SearchResult(NamedTuple):
    """What every algorithm's get_best_move returns."""
    move: int              # chosen column
    value: float           # value of the root
    tree: Node             # root of the search tree
    nodes_expanded: int    # counter for the report