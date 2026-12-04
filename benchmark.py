"""Search-effort benchmark: minimax vs alpha-beta vs alpha-beta + move ordering.

Runs every version on the same mid-game positions and saves the average
positions searched (nodes) and time per move to results/benchmark.csv.

    python benchmark.py
    python benchmark.py --positions 20 --depths 2 4     # quicker run
"""

import argparse
import csv
import os
import random
import time

from connect4.board import Board
from connect4.agents import MinimaxAgent


def make_positions(n, seed=151):
    """Make n mid-game positions by playing 6-12 random moves (games that already ended are skipped)."""
    rng = random.Random(seed)
    positions = []
    while len(positions) < n:
        board = Board()
        for _ in range(rng.randint(6, 12)):
            board.play(rng.choice(board.legal_moves()))
            if board.winner() is not None:
                break
        if board.winner() is None:
            positions.append(board)
    return positions


VERSIONS = [
    # (label, alphabeta, ordering)
    ("minimax", False, False),
    ("alphabeta", True, False),
    ("alphabeta+ordering", True, True),
]


def run_benchmark(positions, depths, max_minimax_depth=6):
    """Run each version at each depth on every position. Returns a list of result rows."""
    rows = []
    for depth in depths:
        for label, alphabeta, ordering in VERSIONS:
            if label == "minimax" and depth > max_minimax_depth:
                continue    # plain minimax is too slow this deep
            agent = MinimaxAgent(depth=depth, alphabeta=alphabeta, ordering=ordering, seed=0)
            total_nodes = 0
            total_time = 0.0
            for board in positions:
                start = time.perf_counter()
                agent.choose(board)
                total_time += time.perf_counter() - start
                total_nodes += agent.nodes
            row = {
                "depth": depth,
                "version": label,
                "avg_nodes": round(total_nodes / len(positions)),
                "avg_time_s": round(total_time / len(positions), 4),
            }
            rows.append(row)
            print(f"depth {depth}  {label:<20} nodes {row['avg_nodes']:>9,}   time {row['avg_time_s']:.4f}s")
    return rows


def save_csv(rows, path="results/benchmark.csv"):
    """Save the result rows to a CSV file (creates the results folder if needed)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--positions", type=int, default=50)
    parser.add_argument("--depths", type=int, nargs="+", default=[2, 4, 6])
    parser.add_argument("--max-minimax-depth", type=int, default=6)
    args = parser.parse_args()

    positions = make_positions(args.positions)
    rows = run_benchmark(positions, args.depths, args.max_minimax_depth)
    save_csv(rows)


if __name__ == "__main__":
    main()
