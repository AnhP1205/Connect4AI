# Connect4AI

Connect Four AI in Python comparing minimax, alpha-beta pruning, move ordering,
expectimax and two evaluation heuristics. COMP 151 (Artificial Intelligence)
final project, University of the Pacific, Fall 2026, by Anh Pham and Hayden Khant.

## Requirements

- Python 3.10 or newer
- `pytest` to run the tests, `matplotlib` to draw the charts

```
pip install pytest matplotlib
```

## How to run

| Command | What it does |
|---|---|
| `python play.py` | Play against the AI in the terminal (alpha-beta, depth 6, H2). Add `--second` to let the AI start, `--depth 4` or `--h1` for a weaker AI |
| `python benchmark.py` | Search effort on 50 fixed mid-game positions: minimax vs alpha-beta vs alpha-beta + ordering at depths 2, 4, 6. Writes `results/benchmark.csv` |
| `python tournament.py` | 100 games for every pairing of agents, first player alternating, seeded. Writes `results/tournament.csv` |
| `python depth_check.py` | Depth 6 vs depth 4 with H1 and with H2 at center bonuses 3, 1 and 0. Writes `results/depth_check.csv` |
| `python charts.py` | Draws the PNG charts in `results/` from the CSV files |
| `python -m pytest` | Runs all 40 tests |

Every script takes `--help`. All runs are seeded, so the same command gives the same CSV.

## File layout

```
connect4/
  board.py        game engine: 6x7 grid, play/undo, legal moves, win detection
  agents.py       RandomAgent, GreedyAgent, MinimaxAgent (alpha-beta, move ordering), ExpectimaxAgent
  heuristics.py   H1 (win/loss only) and H2 (open 3s and 2s + center bonus)
  game.py         play_game(): plays one full game between two agents
tests/            pytest tests for the board, agents, heuristics, expectimax and depth check
benchmark.py      search-effort benchmark
tournament.py     win-rate tournament
depth_check.py    experiment explaining why depth 6 lost to depth 4 with H2
charts.py         report figures
play.py           human vs AI in the terminal
results/          CSV results and PNG charts
```

## The agents

- **Random:** picks any legal column.
- **Greedy:** wins in one move if it can, blocks the opponent's one-move win, otherwise random.
- **Minimax:** depth-limited minimax. Wins score 1,000,000 plus the remaining depth, so it prefers faster wins and slower losses.
- **Alpha-beta:** the same search with alpha-beta pruning. It returns exactly the same scores as minimax.
- **Move ordering:** searches the center columns first (3, 2, 4, 1, 5, 0, 6), so alpha-beta prunes more.
- **Expectimax:** models the opponent as a random player and averages over its moves.

Heuristics used at the depth limit:

- **H1:** every unfinished position scores 0, so the search only sees wins and losses.
- **H2:** +5 for each open window of 3, +2 for each open window of 2, +3 for each disc in the center column, minus the same for the opponent.

## Main results

**Search effort** (average positions searched per move, 50 positions, H1):

| Depth | Minimax | Alpha-beta | Alpha-beta + ordering |
|---|---|---|---|
| 2 | 55 | 50 | 48 |
| 4 | 2,602 | 587 | 501 |
| 6 | 117,301 | 7,062 | 5,231 |

At depth 6, alpha-beta with move ordering searches about 4.5% of the positions plain minimax does.

**Tournament** (100 games per pairing, alpha-beta + ordering):

- H2 beats H1 at the same depth: 99–1 at depth 2 and 97–1 (2 draws) at depth 4.
- H2 at depth 2, 4 and 6 wins every game against Random and Greedy.
- Expectimax (depth 4, H2) beats Random 100–0 but loses all 100 games to alpha-beta at the same depth, because it expects its opponent to play randomly.
- Depth 6 with H2 beat depth 4 only 18 times, lost 49 and drew 33. `depth_check.py` traces this to H2's center bonus:

| Evaluation | Depth 6 wins | Depth 4 wins | Draws |
|---|---|---|---|
| H1 (win/loss only) | 61 | 23 | 16 |
| H2, center bonus 3 (as submitted) | 18 | 49 | 33 |
| H2, center bonus 1 | 51 | 26 | 23 |
| H2, center bonus 0 | 68 | 29 | 3 |

With a smaller center bonus, the deeper search wins again. The full discussion is in the report.

## AI usage

We used Claude (Anthropic) as an assistant during this project: to plan the work,
explain concepts, review and write parts of the code, find the alpha-beta
tie-break bug, run the depth-6 experiment and draft this README and the report.
We read, ran and tested all of the code ourselves.
