"""
algorithms/alphabeta.py 

Minimax with alpha-beta pruning.
Level order: MAX -> MIN -> MAX ... (cut branches when alpha >= beta)

SHARED INTERFACE: every algorithm file must expose exactly this function,
so the GUI and the benchmark script can swap algorithms freely.
"""

from typing import Optional

from core.board import *
from core.node import SearchResult,Node,NodeType
from core.heuristic import evaluate
import math

def get_best_move(board: Board, K: int) -> SearchResult:
    stats={"nodes":0}
    move,value,tree=_maximize(board,K,-math.inf,math.inf,stats) # type: ignore
    return SearchResult(move,value,tree,stats["nodes"]) # type: ignore
    
def _maximize(board:Board,depth:int,alpha,beta,stats) -> tuple[int | None, float, Node]:
    stats["nodes"]+=1
    is_terminal=False
    if board.is_full():
        value = board.utility()
        is_terminal=True
    elif depth == 0:
        value = evaluate(board,AI) # ai is to move to at this leaf
    else:
        value = None
    if value is not None:
        return None, value, Node(NodeType.MAX, board, value, is_leaf=True,is_terminal=is_terminal)

    best_col=None
    max_utility=-math.inf
    children=[]
    
    for col in board.valid_moves():
        child_board=board.copy()
        child_board.drop(col,AI)
        _,val,child_node=_minimize(child_board,depth-1,alpha,beta,stats)
        
        child_node.move=col #which column lead to this node
        children.append(child_node)
        
        if val>max_utility:
            best_col,max_utility=col,val
        if max_utility >= beta: #prune
            for c in board.valid_moves(): # Only for display , dont search thus not counted as expanded nodes
                if c>col:
                    children.append(Node(NodeType.MIN,board,move=c,pruned=True))
            break 
        if max_utility>alpha:
            alpha=max_utility
            
    return best_col,max_utility,Node(type=NodeType.MAX,board=board,value=max_utility,children=children)
        
def _minimize(board:Board,depth:int,alpha,beta,stats) -> tuple[int | None, float, Node]:
    stats["nodes"]+=1
    is_terminal=False
    if board.is_full():
        value = board.utility()
        is_terminal=True
    elif depth == 0 : #human is to move at this leaf
        value = evaluate(board,HUMAN)
    else:
        value = None
    if value is not None:
        return None, value, Node(NodeType.MIN, board, value, is_leaf=True,is_terminal=is_terminal)
    
    
    best_col=None
    min_utility=math.inf
    
    children=[]
    for col in board.valid_moves():
        child=board.copy()
        child.drop(col,HUMAN)
        
        _,val,child_node=_maximize(child,depth-1,alpha,beta,stats)
        child_node.move=col #which column lead to this node
        children.append(child_node)

        if val<min_utility:
            best_col,min_utility=col,val
        if min_utility <= alpha: #prune
            for c in board.valid_moves():
                if c>col:
                    children.append(Node(NodeType.MAX,board,move=c,pruned=True))
            break     
        if min_utility<beta:
            beta=min_utility
            
    return best_col,min_utility,Node(type=NodeType.MIN,board=board,value=min_utility,children=children)