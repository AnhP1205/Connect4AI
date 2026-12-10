"""Why does depth 6 lose to depth 4 with H2? Test the center-column bonus.

H2 gives 3 points per disc in the center column. This script plays depth 6
against depth 4 (alpha-beta + move ordering) with H1 and with H2 using center
bonuses of 3 (the real H2), 1 and 0. Everything else in H2 stays the same.

    python depth_check.py                 # 40 games per setting
    python depth_check.py --games 10      # quicker run
"""

import argparse
from multiprocessing import Pool

from connect4.agents import MinimaxAgent
from connect4.board import COLS, ROWS, other
from connect4.heuristics import CENTER_SCORE, h2, no_heuristic
from tournament import run_pair, save_csv

CENTER_COL = COLS // 2


def h2_with_center(weight):
    """H2, but with `weight` points per center disc instead of CENTER_SCORE."""
    def evaluate(board, player):
        opp = other(player)
        center = sum((board.grid[r][CENTER_COL] == player) - (board.grid[r][CENTER_COL] == opp)
                     for r in range(ROWS))
        return h2(board, player) + (weight - CENTER_SCORE) * center
    return evaluate


SETTINGS = [
    ("H1 (win/loss only)", None),
    ("H2, center bonus 3 (real H2)", 3),
    ("H2, center bonus 1", 1),
    ("H2, center bonus 0", 0),
]


def agent_factory(depth, weight):
    evaluate = no_heuristic if weight is None else h2_with_center(weight)
    label = "h1" if weight is None else f"h2c{weight}"

    def make(seed):
        return MinimaxAgent(depth=depth, evaluate=evaluate, alphabeta=True,
                            ordering=True, seed=seed, label=label)
    return make


def run_setting(job):
    name, weight, games, seed = job
    row = run_pair(agent_factory(6, weight), agent_factory(4, weight), games, seed)
    return {"setting": name, "d6_wins": row["a_wins"], "d4_wins": row["b_wins"],
            "draws": row["draws"], "d6_win_rate": row["a_win_rate"],
            "d6_wins_going_first": row["a_wins_going_first"],
            "d6_wins_going_second": row["a_wins_going_second"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--games", type=int, default=40, help="games per setting (default 40)")
    parser.add_argument("--seed", type=int, default=151, help="base random seed")
    parser.add_argument("--out", default="results/depth_check.csv", help="CSV file to write")
    args = parser.parse_args()

    jobs = [(name, weight, args.games, args.seed) for name, weight in SETTINGS]
    with Pool() as pool:                       # one setting per CPU core
        rows = pool.map(run_setting, jobs)
    for r in rows:
        print(f"{r['setting']:<30} d6 {r['d6_wins']:>3}  d4 {r['d4_wins']:>3}  draws {r['draws']:>3}")
    save_csv(rows, args.out)
    print(f"saved {args.out}")


if __name__ == "__main__":
    main()
