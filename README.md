# Connect 4 AI Agent

A Human vs. Computer Connect 4 game where the computer plays using **Minimax**, **Minimax with Alpha-Beta Pruning**, or **Expectiminimax**, with a depth-limited search and a custom heuristic evaluation function.

## Features

- Human vs. Computer play on a configurable board (width ≥ 7, height ≥ 6)
- Three selectable AI algorithms:
  - Minimax (no pruning)
  - Minimax with alpha-beta pruning
  - Expectiminimax (chance nodes: 0.6 chosen column, 0.2 left, 0.2 right; 0.4 when only one side column is available)
- Depth limit **K** chosen before the game starts
- The game runs until the board is full. The player with the most connected fours wins.
- Minimax tree printed to the console every AI turn, with heuristic values at the leaves
- Draw the latest AI search tree in a scrollable GUI window
- Per-move statistics: time taken and nodes expanded

## Game Rules

- The human goes first. Players take turns dropping discs into a column, and each disc falls to the lowest free cell in its landing column.
- In Expectiminimax games, both players use the same landing distribution. If neither adjacent column is available, the disc stays in the selected column.
- Every group of four consecutive same-colored discs (horizontal, vertical, or diagonal) scores one point. Overlapping fours each count.
- The last drop opens a result dialog. Equal scores are a draw. Choose **Play again** to reuse the same settings or **Back to home** to change them.

## Project Structure

```
connect4-ai/
├── README.md
├── .gitignore
├── main.py                      # entry point
├── core/
│   ├── board.py                # board, moves, connected-fours counting
│   ├── chance.py               # shared landing probabilities
│   ├── node.py                 # tree node (move, type, value, children)
│   ├── game_state.py           # settings and game state
│   └── heuristic.py            # heuristic evaluation function
├── algorithms/
│   ├── minimax.py
│   ├── alphabeta.py
│   └── expecti_minimax.py
├── gui/
│   ├── game_screen.py          # board and click-to-play
│   ├── start_screen.py         # algorithm, K, board size
│   ├── side_panel.py           # scores, stats, end screen
│   └── tree_view.py            # graphical search-tree window
├── utils/
│   └── tree_printer.py         # console tree printer
└── tests/
```

All algorithms expose the same interface so the GUI and benchmarks can swap them freely:

```python
get_best_move(board, K) -> (move, value, tree, nodes_expanded)
```


## Run locally

Use Python 3.10 or newer with Tkinter. From the repository root, run:

```bash
python main.py
```

After the computer's first move, click **View search tree** in the side panel to see a graphical, scrollable tree with colored nodes and connecting branches. Choose a visible depth in the tree window; the display is capped at 2,000 nodes to keep large searches responsive. The terminal continues to print the complete tree on each computer turn.


## Final report

### Engine and interface

The engine stores the board as a row-major grid of integers. Row zero is the top, and the cell values are 0 for empty, 1 for human, and 2 for computer. A move scans upward from the bottom of its landing column for the first vacant cell. Scoring checks each horizontal, vertical, and diagonal window of four cells. The board is terminal when all columns are full. Terminal utility is the computer's score minus the human's score.

The Tkinter interface validates the starting parameters and displays the board, scores, move timing, and final result. The animation uses the actual landing column. Search and console output run on a worker thread while the GUI handles drawing and input on Tk's main thread. The move timer measures the search itself. Both players use deterministic drops in the two minimax modes and the shared probability distribution in Expectiminimax.

### Search algorithms

- **Minimax** builds a tree of shared `Node` objects, keeping the position, incoming move, value, and children at each node. Each simulated move gets an independent copy of the board. MAX chooses the highest child value and MIN chooses the lowest. All legal children are evaluated.
- **Alpha-beta minimax** carries lower and upper bounds through the same MAX/MIN search. It skips siblings when the remaining choices cannot affect the result. The console marks skipped branches as `PRUNED`.
- **Expectiminimax** inserts a CHANCE node after each MAX or MIN decision. It backs up the probability-weighted average of possible landings. The chosen column has probability 0.6; two available neighbors receive 0.2 each, or the sole available neighbor receives 0.4. If both are unavailable, the chosen column receives probability 1. Each decision and its landing consume one move of search depth.

All three searches check for a full board before the depth cutoff. Nonterminal cutoff leaves use the shared heuristic with the next player as context. Equal root values favor the leftmost legal column. Reported node counts include the root and visited leaves, include chance nodes where applicable, and exclude skipped alpha-beta branches.

### Heuristic

The evaluation is a weighted sum of computer-minus-human features. Four-in-a-row counts have weight 1.00, open threes 0.49, open twos 0.22, and center-column discs 0.09. A playable open three receives a weight adjustment of −0.38, with an additional 0.55 for playable open threes owned by the side about to move. Mixed-color windows contribute nothing. Positive values favor the computer.

### Search comparison

Each search started from the same 6 × 7 position after a human disc landed in the center column (index 3). Each time is the median of five calls to `get_best_move`, measured with `perf_counter` on Windows x64 with Python 3.13.5. Times include building the search tree. Console printing and GUI animation were outside the timed calls.

| K | Minimax (ms) | Nodes | Alpha-beta (ms) | Nodes | Expectiminimax (ms) | Nodes |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.27 | 8 | 0.30 | 8 | 0.73 | 27 |
| 2 | 1.80 | 57 | 1.36 | 39 | 15.33 | 521 |
| 3 | 13.94 | 400 | 5.99 | 181 | 293.25 | 9,907 |
| 4 | 102.66 | 2,801 | 28.24 | 883 | 7,392.75 | 188,241 |

At K = 4, alpha-beta visited about 68% fewer nodes than unpruned minimax on this position. Expectiminimax explored multiple outcomes per move and visited 188,241 nodes. Timing and pruning effectiveness vary with the board and depth.

### Sample runs and complete search trees

The computer searched the following late-game test position at K = 1. `H` is human, `A` is computer, and columns are zero-indexed in the output.

```text
. . A H . H A
H A H A H A H
A H A H A H A
H A H A H A H
A H A H A H A
H A H A H A H
0 1 2 3 4 5 6
```

Minimax and alpha-beta each visited four nodes and chose column 0. Both printed the same tree at this depth.

```text
MAX  ROOT  value=-0.55
|-- MIN  col 0  h=-0.55 (heuristic)  <-- best
|-- MIN  col 1  h=-0.78 (heuristic)
`-- MIN  col 4  h=-0.55 (heuristic)
```

Expectiminimax visited nine nodes and chose column 4. Columns 0 and 1 can spill into one another, while column 4 has two full neighbors.

```text
MAX  ROOT  value=-0.55
|-- CHANCE  AI drops col 0  EV=-0.64
|   |-- MIN  [p=0.60] lands col 0  h=-0.55 (heuristic)
|   `-- MIN  [p=0.40] lands col 1  h=-0.78 (heuristic)
|-- CHANCE  AI drops col 1  EV=-0.69
|   |-- MIN  [p=0.40] lands col 0  h=-0.55 (heuristic)
|   `-- MIN  [p=0.60] lands col 1  h=-0.78 (heuristic)
`-- CHANCE  AI drops col 4  EV=-0.55  <-- best
    `-- MIN  [p=1.00] lands col 4  h=-0.55 (heuristic)
```

### Validation

Board and Expectiminimax checks passed. A 42-turn engine run completed with each algorithm on a 6 × 7 board. GUI smoke tests exercised the setup screen and a human and computer turn in each mode. The final-result dialog was checked with both navigation buttons.
