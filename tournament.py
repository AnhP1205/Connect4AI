"""Tournament: play many games between pairs of agents and save the results.

Every pair plays N games. Who moves first alternates each game, and every game
is seeded, so a run can be repeated exactly.

    python tournament.py                    # 100 games per pair
    python tournament.py --games 20         # quicker run
    python tournament.py --out results/test.csv
"""

import argparse
import csv
import os
import time

from connect4.agents import RandomAgent, GreedyAgent, MinimaxAgent, ExpectimaxAgent
from connect4.heuristics import h2
from connect4.game import play_game


def ab(depth, heuristic):
    """Factory for an alpha-beta + move-ordering agent with heuristic 'h1' or 'h2'."""
    evaluate = h2 if heuristic == "h2" else None

    def make(seed):
        if evaluate is None:
            return MinimaxAgent(depth=depth, alphabeta=True, ordering=True, seed=seed, label="h1")
        return MinimaxAgent(depth=depth, evaluate=evaluate, alphabeta=True,
                            ordering=True, seed=seed, label="h2")
    return make


def expectimax(depth, heuristic):
    """Factory for an expectimax agent (random-opponent model) with heuristic 'h1' or 'h2'."""
    def make(seed):
        if heuristic == "h2":
            return ExpectimaxAgent(depth=depth, evaluate=h2, ordering=True, seed=seed, label="h2")
        return ExpectimaxAgent(depth=depth, ordering=True, seed=seed, label="h1")
    return make


def rand(seed):
    return RandomAgent(seed=seed)


def greedy(seed):
    return GreedyAgent(seed=seed)


# Each pairing is (agent A, agent B).
PAIRINGS = [
    # every AI configuration vs. the two baselines
    (ab(2, "h1"), rand), (ab(2, "h1"), greedy),
    (ab(2, "h2"), rand), (ab(2, "h2"), greedy),
    (ab(4, "h1"), rand), (ab(4, "h1"), greedy),
    (ab(4, "h2"), rand), (ab(4, "h2"), greedy),
    (ab(6, "h2"), rand), (ab(6, "h2"), greedy),
    # heuristic comparison at equal depth
    (ab(2, "h2"), ab(2, "h1")),
    (ab(4, "h2"), ab(4, "h1")),
    # depth comparison with the same heuristic
    (ab(4, "h2"), ab(2, "h2")),
    (ab(6, "h2"), ab(4, "h2")),
    # expectimax vs. the baselines and vs. minimax
    (expectimax(4, "h2"), rand), (expectimax(4, "h2"), greedy),
    (expectimax(4, "h2"), ab(4, "h2")),
]


class Tracked:
    """Wraps an agent and records time and search nodes for each move it chooses."""

    def __init__(self, agent):
        self.agent = agent
        self.name = agent.name
        self.moves = 0
        self.seconds = 0.0
        self.nodes = 0

    def choose(self, board):
        start = time.perf_counter()
        col = self.agent.choose(board)
        self.seconds += time.perf_counter() - start
        self.nodes += getattr(self.agent, "nodes", 0)   # random/greedy have no node count
        self.moves += 1
        return col


def run_pair(make_a, make_b, games, seed):
    """Play `games` games. A moves first in even games, B in odd games."""
    a_wins = b_wins = draws = 0
    a_first_wins = a_second_wins = 0
    a_stats = {"moves": 0, "seconds": 0.0, "nodes": 0}
    b_stats = {"moves": 0, "seconds": 0.0, "nodes": 0}
    name_a = name_b = None
    for g in range(games):
        a = Tracked(make_a(seed + g))
        b = Tracked(make_b(seed + 100_000 + g))
        name_a, name_b = a.name, b.name
        a_first = (g % 2 == 0)
        if a_first:
            result = play_game(a, b)
            a_won, b_won = result == 1, result == 2
        else:
            result = play_game(b, a)
            a_won, b_won = result == 2, result == 1
        if a_won:
            a_wins += 1
            if a_first:
                a_first_wins += 1
            else:
                a_second_wins += 1
        elif b_won:
            b_wins += 1
        else:
            draws += 1
        for tracked, stats in ((a, a_stats), (b, b_stats)):
            stats["moves"] += tracked.moves
            stats["seconds"] += tracked.seconds
            stats["nodes"] += tracked.nodes

    def per_move(stats, key, scale=1):
        return round(stats[key] / stats["moves"] * scale, 1) if stats["moves"] else 0

    return {
        "agent_a": name_a,
        "agent_b": name_b,
        "games": games,
        "a_wins": a_wins,
        "b_wins": b_wins,
        "draws": draws,
        "a_win_rate": round(a_wins / games, 3),
        "a_wins_going_first": a_first_wins,
        "a_wins_going_second": a_second_wins,
        "a_avg_nodes": per_move(a_stats, "nodes"),
        "a_avg_ms": per_move(a_stats, "seconds", 1000),
        "b_avg_nodes": per_move(b_stats, "nodes"),
        "b_avg_ms": per_move(b_stats, "seconds", 1000),
    }


def save_csv(rows, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--games", type=int, default=100, help="games per pair (default 100)")
    parser.add_argument("--seed", type=int, default=151, help="base random seed")
    parser.add_argument("--out", default="results/tournament.csv", help="CSV file to write")
    args = parser.parse_args()

    rows = []
    for make_a, make_b in PAIRINGS:
        row = run_pair(make_a, make_b, args.games, args.seed)
        rows.append(row)
        print(f"{row['agent_a']:>18} vs {row['agent_b']:<18} "
              f"{row['a_wins']:>3}-{row['b_wins']:<3} draws {row['draws']:<3} "
              f"({row['a_avg_ms']} ms/move)", flush=True)
        save_csv(rows, args.out)            # save after every pair so nothing is lost
    print(f"saved {args.out}")


if __name__ == "__main__":
    main()
