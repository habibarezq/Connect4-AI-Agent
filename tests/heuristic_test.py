"""Tests for core/heuristic.py.

Run from the project root:  python -m tests.heuristic_test

Assumptions (change the helpers below if your code differs):
  - Board() builds an empty 6x7 board, with board.grid[row][col], row 0 = top.
  - core.heuristic exposes evaluate, make_evaluator and DEFAULT_WEIGHTS.
"""
import random
import sys

from core.board import Board, EMPTY, HUMAN, AI
from core.heuristic import evaluate, make_evaluator, DEFAULT_WEIGHTS

ROWS, COLS = 6, 7
passed = failed = 0


# ---------------------------------------------------------------- helpers
def check(name, cond):
    global passed, failed
    if cond:
        passed += 1
    else:
        failed += 1
        print(f"FAIL: {name}")


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol


def zero_weights(**overrides):
    """All factors off except the ones given, to isolate one term."""
    w = {k: 0.0 for k in DEFAULT_WEIGHTS}
    w.update(overrides)
    return w


CHARS = {".": EMPTY, "H": HUMAN, "A": AI}
SWAP = {EMPTY: EMPTY, HUMAN: AI, AI: HUMAN}


def build(*rows):
    """Build a board from the bottom up. Give the filled rows from the top
    of the filled region down to the bottom row; the rest is padded empty.
    Each row is a 7-char string of '.', 'H', 'A'."""
    b = Board()
    padded = ["." * COLS] * (ROWS - len(rows)) + list(rows)
    for r, line in enumerate(padded):
        assert len(line) == COLS
        for c, ch in enumerate(line):
            b.grid[r][c] = CHARS[ch]
    return b


def swapped(b):
    s = b.copy()
    for r in range(ROWS):
        for c in range(COLS):
            s.grid[r][c] = SWAP[b.grid[r][c]]
    return s


def random_board(rng, moves):
    """Gravity-valid random board, players alternating, written to grid directly."""
    b = Board()
    player = HUMAN
    for _ in range(moves):
        cols = [c for c in range(COLS) if b.grid[0][c] == EMPTY]
        if not cols:
            break
        c = rng.choice(cols)
        r = max(r for r in range(ROWS) if b.grid[r][c] == EMPTY)
        b.grid[r][c] = player
        player = AI if player == HUMAN else HUMAN
    return b


def snapshot(b):
    return [row[:] for row in b.grid]


# ------------------------------------------------------------------ tests
def test_empty_board():
    check("empty board scores 0", close(evaluate(Board()), 0.0))
    ev = make_evaluator(zero_weights(four=1, three=.3, two=.1, center=.05, playable=.2))
    check("empty board scores 0 (custom weights)", close(ev(Board()), 0.0))


def test_symmetry():
    """Swapping AI and HUMAN must exactly negate the score."""
    rng = random.Random(42)
    ok = True
    for moves in list(range(0, 43, 3)) * 5:
        b = random_board(rng, moves)
        if not close(evaluate(b), -evaluate(swapped(b)), 1e-9):
            ok = False
            print(b)
            break
    check("color symmetry on 70 random boards", ok)


def test_dead_window():
    w = zero_weights(four=1, three=.3, two=.1)
    ev = make_evaluator(w)
    dead = build("AAH....")
    live = build("AA.....")
    check("A A H _ window is dead (score 0)", close(ev(dead), 0.0))
    check("A A _ _ window counts as an open two", close(ev(live), 0.1))


def test_open_three_and_two():
    ev = make_evaluator(zero_weights(four=1, three=.3, two=.1))
    # windows: cols0-3 three (+.3), cols1-4 two (+.1), cols2-5 single disc
    b = build("AAA....")
    check("open three + overlapping two = 0.4", close(ev(b), 0.4))
    check("human version is exactly negative", close(ev(swapped(b)), -0.4))
    check("AI open three gives positive value", evaluate(b) > 0)
    check("human open three gives negative value", evaluate(swapped(b)) < 0)


def test_banked_four():
    ev = make_evaluator(zero_weights(four=1, three=.3, two=.1))
    # cols0-3 four (1.0), cols1-4 three (.3), cols2-5 two (.1), cols3-6 single
    b = build("AAAA...")
    check("four in a row + leftover windows = 1.4", close(ev(b), 1.4))
    five = build("AAAAA..")
    # 2 fours (2.0) + cols2-5 three (.3) + cols3-6 two (.1) -> 2.4
    check("5 in a row banks two fours", close(ev(five), 2.4))


def test_four_dominates():
    """A banked four must outweigh any realistic pile of threes/twos."""
    four_only = build("AAAA...")
    threes_only = build("AA.AA..")  # two A _ A windows: threes but no four
    check("a banked four beats an open three", evaluate(four_only) > evaluate(threes_only))


def test_playable_bonus():
    ev = make_evaluator(zero_weights(playable=1.0))
    playable = build("AAA....")                 # empty cell (5,3) is on the bottom row
    unplayable = build("AAA....", "HAH....")    # empty cell (4,3) has nothing below it
    # NOTE: build() takes rows top-to-bottom, so the unplayable board is:
    #   row 4: AAA....   row 5: HAH....
    unplayable = build("AAA....", "HAH....")
    check("three with a playable gap gets the bonus", close(ev(playable), 1.0))
    check("three with a floating gap gets no bonus", close(ev(unplayable), 0.0))
    check("human playable threat is subtracted", close(ev(swapped(playable)), -1.0))


def test_center_column():
    ev = make_evaluator(zero_weights(center=1.0))
    check("two AI discs in center = +2", close(ev(build("...A...", "...A...")), 2.0))
    check("one human disc in center = -1", close(ev(build("...H...")), -1.0))
    check("off-center discs add nothing", close(ev(build("AA.....")), 0.0))


def test_full_board_matches_utility():
    """No open windows on a full board, so only the center term may differ."""
    rng = random.Random(7)
    ev_nocenter = make_evaluator(zero_weights(four=1, three=.3, two=.1, playable=.2))
    ok_exact = ok_default = True
    for _ in range(25):
        b = random_board(rng, ROWS * COLS)
        if not b.is_full():
            ok_exact = False
            break
        if not close(ev_nocenter(b), b.utility(), 1e-9):
            ok_exact = False
        # with default weights only the center term can differ
        if abs(evaluate(b) - b.utility()) > ROWS * DEFAULT_WEIGHTS["center"] + 1e-6:
            ok_default = False
    check("full board: heuristic == utility() (center term off)", ok_exact)
    check("full board: default heuristic within center-term of utility()", ok_default)


def test_purity_and_type():
    rng = random.Random(3)
    b = random_board(rng, 20)
    before = snapshot(b)
    v1 = evaluate(b)
    v2 = evaluate(b)
    check("evaluate does not mutate the board", snapshot(b) == before)
    check("evaluate is deterministic", v1 == v2)
    check("evaluate returns a number", isinstance(v1, (int, float)))
    check("evaluate rounded to 2 decimals", v1 == round(v1, 2))


def test_four_swing():
    """One extra banked four for the AI must raise the score by about one unit."""
    ev = make_evaluator(zero_weights(four=1))
    base = build("AAA....")
    won = build("AAAA...")
    check("completing a four adds exactly +1 with only the four term", close(ev(won) - ev(base), 1.0))


if __name__ == "__main__":
    test_empty_board()
    test_symmetry()
    test_dead_window()
    test_open_three_and_two()
    test_banked_four()
    test_four_dominates()
    test_playable_bonus()
    test_center_column()
    test_full_board_matches_utility()
    test_purity_and_type()
    test_four_swing()
    print(f"{passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)