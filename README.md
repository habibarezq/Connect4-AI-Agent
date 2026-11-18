# Connect 4 AI Agent

A Human vs. Computer Connect 4 game where the computer plays using **Minimax**, **Minimax with Alpha-Beta Pruning**, or **Expectiminimax**, with a depth-limited search and a custom heuristic evaluation function.

## Features

- Human vs. Computer play on a configurable board (width ≥ 7, height ≥ 6)
- Three selectable AI algorithms:
  - Minimax (no pruning)
  - Minimax with alpha-beta pruning
  - Expectiminimax (chance nodes: 0.6 chosen column, 0.2 left, 0.2 right; 0.4 when only one side column is available)
- Depth limit **K** chosen before the game starts
- Game runs **until the board is full**; the winner is the player with the **most connected-fours**
- Minimax tree printed to the console every AI turn, with heuristic values at the leaves
- Per-move statistics: time taken and nodes expanded
- Tree visualization in the GUI 

## Game Rules

- Players take turns dropping discs into a column; the disc falls to the lowest free cell.
- Every group of four consecutive same-colored discs (horizontal, vertical, or diagonal) scores one point. Overlapping fours each count.
- The game ends only when the board is full. Most connected-fours wins; equal scores are a tie.

## Project Structure

```
connect4-ai/
├── README.md
├── requirements.txt
├── .gitignore
├── app.py                      # entry point
├── core/
│   ├── board.py                # board, moves, connected-fours counting
│   ├── node.py                 # tree node (move, type, value, children)
│   ├── game_state.py           # settings and game state
│   └── heuristic.py            # heuristic evaluation function
├── algorithms/
│   ├── minimax.py
│   ├── alphabeta.py
│   └── expectiminimax.py
├── frontend/
│   ├── game_screen.py          # board and click-to-play
│   ├── start_screen.py         # algorithm, K, board size
│   ├── side_panel.py           # scores, stats, end screen
│   └── tree_view.py            # tree visualization (bonus)
├── utils/
│   └── tree_printer.py         # console tree printer
├── benchmarks/
│   └── run_benchmarks.py       # time and nodes expanded vs. K
├── tests/
└── report/
```

All algorithms expose the same interface so the GUI and benchmarks can swap them freely:

```python
get_best_move(board, K) -> (move, value, tree, nodes_expanded)
```


```bash
# clone
git clone https://github.com/<your-username>/Connect4-AI-Agent.git
cd Connect4-AI-Agent

# install dependencies
pip install -r requirements.txt

# run the game
streamlit run app.py
```

**Run the tests:**

```bash
python -m pytest tests/
```

**Run the benchmarks:**

```bash
python benchmarks/run_benchmarks.py
```

