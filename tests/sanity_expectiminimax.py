"""
Does expectiminimax actually WORK? (not just "is the tree consistent")
Run from the project root:   python -m tests.sanity_expectiminimax
"""
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.board import Board, AI, HUMAN
from core.chance import landing_distribution
from algorithms import alphabeta, expecti_minimax
from utils.tree_printer import print_tree


def banner(t): print("\n" + "=" * 8, t, "=" * 8)


# ---------------------------------------------------------------- CHECK 1
banner("1) Hand-check one chance node (do the arithmetic yourself)")
res = expecti_minimax.get_best_move(Board(), 2)
chance = res.tree.children[3]                       # AI drops col 3
print(f"CHANCE node 'AI drops col {chance.move}' says EV = {chance.value:.4f}")
terms = [f"{c.prob}*{c.value:.4f}" for c in chance.children]
print("recompute by hand:  " + " + ".join(terms))
print(f"                 =  {round(sum(c.prob * c.value for c in chance.children), 4) + 0.0:.4f}")
print("-> they must match. Also check: the root value equals the largest EV below it.")


# ---------------------------------------------------------------- CHECK 2
banner("2) With NO randomness, expectiminimax must equal plain minimax")
original = expecti_minimax.landing_distribution
expecti_minimax.landing_distribution = lambda board, col: [(col, 1.0)]   # always lands where chosen
ok = True
for K in (1, 2, 3):
    e = expecti_minimax.get_best_move(Board(), K)
    a = alphabeta.get_best_move(Board(), K)
    same = abs(e.value - a.value) < 1e-9 and e.move == a.move
    ok &= same
    print(f"K={K}: expecti value={e.value:.2f} move={e.move} | alphabeta value={a.value:.2f} move={a.move}  {'OK' if same else 'MISMATCH'}")
expecti_minimax.landing_distribution = original
print("-> ALL OK means your levels/values agree with Member 2's independent code." if ok else "-> MISMATCH: investigate!")


# ---------------------------------------------------------------- CHECK 3
banner("3) Does it take a point that is available right now?")
b = Board()                                        # AI has 3 in a row on the bottom, col 3 open
for c in (0, 1, 2):
    b.drop(c, AI)
for c in (0, 1, 2):
    b.drop(c, HUMAN)
r = expecti_minimax.get_best_move(b, 2)
print(f"AI has bottom row cols 0-2 -> expected move 3 (complete the four): got {r.move}")
# NOTE: do NOT expect it to always BLOCK a human three. In THIS assignment one
# four is just +1 point (the game runs until the board is full), so allowing a
# four can be a fair trade for building more of your own. Check 2 already proves
# the search itself is exact; blocking behaviour comes from the heuristic.


# ---------------------------------------------------------------- CHECK 4
banner("4) Play full games: expectiminimax AI vs a RANDOM human")
def drop_with_slip(board, col, player):             # the real game's 0.6/0.2/0.2 rule
    cols, probs = zip(*landing_distribution(board, col))
    board.drop(random.choices(cols, weights=probs)[0], player)

random.seed(1)
wins = ties = 0
GAMES, K = 5, 3
for g in range(GAMES):
    board, turn = Board(), HUMAN
    while not board.is_full():
        if turn == HUMAN:
            drop_with_slip(board, random.choice(board.valid_moves()), HUMAN)
        else:
            drop_with_slip(board, expecti_minimax.get_best_move(board, K).move, AI)
        turn = AI if turn == HUMAN else HUMAN
    a, h = board.count_fours(AI), board.count_fours(HUMAN)
    wins += a > h; ties += a == h
    print(f"game {g + 1}: AI fours={a}  human fours={h}  -> {'AI wins' if a > h else 'tie' if a == h else 'human wins'}")
print(f"AI won {wins}/{GAMES}, tied {ties}. A working AI should beat a random player almost every game.")
