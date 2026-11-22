"""tuning/match.py

Play candidate heuristic weights against baseline weights with alpha-beta
and report win/draw/loss. Games are paired: each random opening is played
twice with the two weight sets swapping sides, so neither gets an advantage.

Run from the project root:
    python -m tuning.match --games 25 --k 3
"""
import argparse
import json
import random
from math import comb

import algorithms.alphabeta as ab
from core.board import Board, HUMAN, AI
from core.heuristic import make_evaluator

# the original hand-tuned weights (before any learning)
BASELINE = {"four": 1.0, "three": 0.30, "two": 0.08,
            "center": 0.03, "playable": 0.20, "to_move": 0.50}

SWAP = {0: 0, HUMAN: AI, AI: HUMAN}


def swap_colors(board):
    s = board.copy()
    for r, row in enumerate(board.grid):
        for c, v in enumerate(row):
            s.grid[r][c] = SWAP[v]
    return s


def make_opening(rng, plies):
    scratch, cols, player = Board(), [], HUMAN
    for _ in range(plies):
        col = rng.choice(scratch.valid_moves())
        scratch.drop(col, player)
        cols.append(col)
        player = AI if player == HUMAN else HUMAN
    return cols


def play(opening, first, k, ev_ai, ev_hu):
    """Returns AI fours - Human fours for one full game."""
    board, to_move = Board(), first
    for col in opening:
        board.drop(col, to_move)
        to_move = HUMAN if to_move == AI else AI
    original = ab.evaluate
    try:
        while not board.is_full():
            if to_move == AI:
                ab.evaluate = ev_ai
                col = ab.get_best_move(board, k).move
            else:                       # human side searches on the color-swapped board
                ab.evaluate = ev_hu
                col = ab.get_best_move(swap_colors(board), k).move
            board.drop(col, to_move)
            to_move = HUMAN if to_move == AI else AI
    finally:
        ab.evaluate = original
    return board.utility()


def sign_test(wins, losses):
    n = wins + losses
    if n == 0:
        return 1.0
    k = max(wins, losses)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--weights", default="tuning/learned_weights.json", help="candidate weights (json)")
    p.add_argument("--baseline", default=None, help="baseline weights (json); default = original hand-tuned")
    p.add_argument("--four-one", action="store_true", help="force candidate four weight to 1.0")
    p.add_argument("--games", type=int, default=25, help="number of paired openings (2 games each)")
    p.add_argument("--k", type=int, default=3)
    p.add_argument("--opening", type=int, default=4, help="random opening plies")
    p.add_argument("--seed", type=int, default=0)
    args = p.parse_args()

    cand_w = json.load(open(args.weights))
    if args.four_one:
        cand_w["four"] = 1.0
    base_w = json.load(open(args.baseline)) if args.baseline else BASELINE
    cand, base = make_evaluator(cand_w), make_evaluator(base_w)

    rng = random.Random(args.seed)
    diffs = []                                   # candidate fours - baseline fours, per game
    for g in range(args.games):
        opening = make_opening(rng, args.opening)
        first = AI if g % 2 == 0 else HUMAN
        diffs.append(play(opening, first, args.k, cand, base))      # candidate = AI
        diffs.append(-play(opening, first, args.k, base, cand))     # candidate = HUMAN
        print(f"pair {g + 1}/{args.games} done", end="\r")

    wins = sum(d > 0 for d in diffs)
    losses = sum(d < 0 for d in diffs)
    draws = len(diffs) - wins - losses
    print(f"\nK={args.k}, {len(diffs)} games: candidate W {wins} / D {draws} / L {losses}")
    print(f"average four-difference (candidate - baseline): {sum(diffs) / len(diffs):+.2f}")
    print(f"sign-test p-value (ignoring draws): {sign_test(wins, losses):.3f}")


if __name__ == "__main__":
    main()