"""tuning/fit_weights.py

Learn heuristic weights by ridge regression: features -> final utility.

Run from the project root (after generate_data):
    python -m tuning.fit_weights
"""
import argparse
import json

import numpy as np

from core.heuristic import FEATURE_NAMES, DEFAULT_WEIGHTS


def ridge(X, y, lam):
    n = X.shape[1]
    return np.linalg.solve(X.T @ X + lam * np.eye(n), X.T @ y)


def rmse(X, y, w):
    return float(np.sqrt(np.mean((X @ w - y) ** 2)))


def r2(X, y, w):
    ss_res = np.sum((y - X @ w) ** 2)
    ss_tot = np.sum((y - y.mean()) ** 2)
    return float(1 - ss_res / ss_tot) if ss_tot > 0 else float("nan")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="tuning/data.npz")
    p.add_argument("--lam", type=float, default=1.0, help="ridge strength")
    p.add_argument("--out", default="tuning/learned_weights.json")
    args = p.parse_args()

    d = np.load(args.data)
    X, y, ply, gid = d["X"], d["y"], d["ply"], d["gid"]

    test = (gid % 5 == 0)                       # split by GAME, not by position
    Xtr, ytr, Xte, yte, pte = X[~test], y[~test], X[test], y[test], ply[test]

    # Symmetry: a color-swapped position has negated features and negated label.
    Xfit = np.vstack([Xtr, -Xtr])
    yfit = np.concatenate([ytr, -ytr])

    w = ridge(Xfit, yfit, args.lam)             # no intercept: empty board must score 0
    w_def = np.array([DEFAULT_WEIGHTS[k] for k in FEATURE_NAMES])

    print(f"{len(Xtr)} train / {len(Xte)} test positions\n")
    print(f"{'feature':<10}{'hand-tuned':>12}{'learned':>10}")
    for k, a, b in zip(FEATURE_NAMES, w_def, w):
        print(f"{k:<10}{a:>12.3f}{b:>10.3f}")

    print(f"\n{'':<10}{'RMSE':>10}{'R^2':>8}   (held-out games)")
    print(f"{'hand-tuned':<10}{rmse(Xte, yte, w_def):>10.3f}{r2(Xte, yte, w_def):>8.3f}")
    print(f"{'learned':<10}{rmse(Xte, yte, w):>10.3f}{r2(Xte, yte, w):>8.3f}")

    print("\nTest RMSE by game phase (learned | hand-tuned):")
    for lo, hi in ((1, 14), (15, 28), (29, 41)):
        m = (pte >= lo) & (pte <= hi)
        if m.any():
            print(f"  ply {lo:>2}-{hi:<2}: {rmse(Xte[m], yte[m], w):.3f} | {rmse(Xte[m], yte[m], w_def):.3f}")

    learned = {k: round(float(v), 3) for k, v in zip(FEATURE_NAMES, w)}
    with open(args.out, "w") as f:
        json.dump(learned, f, indent=2)
    print(f"\nsaved {args.out}. Paste into core/heuristic.py:\n")
    print("DEFAULT_WEIGHTS = {")
    for k, v in learned.items():
        print(f'    "{k}": {v},')
    print("}")


if __name__ == "__main__":
    main()