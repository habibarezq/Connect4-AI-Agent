"""tuning/generate_data.py

Self-play data for learning heuristic weights (Approach 1: regression).

Every position of every game is stored as (feature vector, ply, game id) and
labelled with the game's FINAL utility (AI fours - Human fours).

Run from the project root:
    python -m tuning.generate_data --games 300 --kmax 3
"""
import argparse
import os
import random
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from core.board import Board, HUMAN, AI
from core.heuristic import features, FEATURE_NAMES
from algorithms.alphabeta import get_best_move

SWAP = {0: 0, HUMAN: AI, AI: HUMAN}


def swap_colors(board):
    """Same position with AI and HUMAN exchanged, so get_best_move (which always
    maximizes for AI) can also choose the human's move."""
    s = board.copy()
    for r, row in enumerate(board.grid):
        for c, v in enumerate(row):
            s.grid[r][c] = SWAP[v]
    return s


def play_game(seed, k_ai, k_hu, eps):
    rng = random.Random(seed)
    board = Board()
    to_move = rng.choice((AI, HUMAN))
    feats, plies = [], []
    ply = 0
    while not board.is_full():
        if rng.random() < eps:
            col = rng.choice(board.valid_moves())          # exploration
        elif to_move == AI:
            col = get_best_move(board, k_ai).move
        else:
            col = get_best_move(swap_colors(board), k_hu).move
        board.drop(col, to_move)
        ply += 1
        to_move = HUMAN if to_move == AI else AI
        if not board.is_full():                            # full board = exact utility, not needed
            f = features(board, to_move)
            feats.append([f[k] for k in FEATURE_NAMES])
            plies.append(ply)
    return feats, plies, board.utility()


def _run(job):
    gid, seed, k_ai, k_hu, eps = job
    feats, plies, final = play_game(seed, k_ai, k_hu, eps)
    return gid, feats, plies, final


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--games", type=int, default=300)
    p.add_argument("--kmax", type=int, default=3, help="each side picks K in 1..kmax per game")
    p.add_argument("--eps", type=float, default=0.10, help="probability of a random move")
    p.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", default="tuning/data.npz")
    args = p.parse_args()

    rng = random.Random(args.seed)
    jobs = [(g, rng.randrange(10**9), rng.randint(1, args.kmax),
             rng.randint(1, args.kmax), args.eps) for g in range(args.games)]

    X, y, ply, gid = [], [], [], []
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for done, (g, feats, plies, final) in enumerate(ex.map(_run, jobs), 1):
            X.extend(feats)
            ply.extend(plies)
            y.extend([final] * len(feats))
            gid.extend([g] * len(feats))
            if done % 10 == 0 or done == args.games:
                print(f"{done}/{args.games} games, {len(X)} positions")

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    np.savez_compressed(args.out, X=np.array(X, dtype=float), y=np.array(y, dtype=float),
                        ply=np.array(ply), gid=np.array(gid))
    print(f"saved {args.out}  (features: {', '.join(FEATURE_NAMES)})")


if __name__ == "__main__":
    main()