"""Make the report charts from the CSV files in results/.

    python charts.py

Reads  results/benchmark.csv and results/tournament.csv
Writes results/nodes_by_depth.png, win_rate_by_depth.png, head_to_head.png
"""

import argparse
import csv
import re

import matplotlib
matplotlib.use("Agg")                     # draw to files, no window needed
import matplotlib.pyplot as plt


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def depth_of(name):
    """'ab+ord-d4-h2' -> 4"""
    return int(re.search(r"-d(\d+)-", name).group(1))


def heuristic_of(name):
    """'ab+ord-d4-h2' -> 'h2'"""
    return name.rsplit("-", 1)[1]


def nodes_by_depth(benchmark_csv, out):
    rows = read_csv(benchmark_csv)
    versions = ["minimax", "alphabeta", "alphabeta+ordering"]
    plt.figure(figsize=(6, 4))
    for version in versions:
        points = sorted((int(r["depth"]), float(r["avg_nodes"])) for r in rows if r["version"] == version)
        plt.plot([p[0] for p in points], [p[1] for p in points], marker="o", label=version)
    plt.yscale("log")
    plt.xticks(sorted({int(r["depth"]) for r in rows}))
    plt.xlabel("Search depth")
    plt.ylabel("Average nodes per move (log scale)")
    plt.title("Nodes searched by depth")
    plt.legend()
    plt.grid(True, which="both", alpha=0.3)
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    plt.close()


def win_rate_by_depth(tournament_csv, out):
    """Win rate of alpha-beta agents against the random and greedy baselines."""
    rows = read_csv(tournament_csv)
    series = {}
    for r in rows:
        if r["agent_b"] not in ("random", "greedy") or not r["agent_a"].startswith("ab"):
            continue
        key = f"{heuristic_of(r['agent_a']).upper()} vs {r['agent_b']}"
        series.setdefault(key, []).append((depth_of(r["agent_a"]), float(r["a_win_rate"]) * 100))
    plt.figure(figsize=(6, 4))
    for key, points in sorted(series.items()):
        points.sort()
        plt.plot([p[0] for p in points], [p[1] for p in points], marker="o", label=key)
    plt.xticks([2, 4, 6])
    plt.ylim(0, 105)
    plt.xlabel("Search depth")
    plt.ylabel("Win rate (%)")
    plt.title("Alpha-beta win rate by depth")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    plt.close()


def head_to_head(tournament_csv, out):
    """Stacked bars: wins / draws / losses of agent A in every pairing."""
    rows = read_csv(tournament_csv)
    labels = [f"{r['agent_a']}\nvs {r['agent_b']}" for r in rows]
    wins = [int(r["a_wins"]) / int(r["games"]) * 100 for r in rows]
    draws = [int(r["draws"]) / int(r["games"]) * 100 for r in rows]
    losses = [int(r["b_wins"]) / int(r["games"]) * 100 for r in rows]
    y = range(len(rows))
    plt.figure(figsize=(8, 0.5 * len(rows) + 1.5))
    plt.barh(y, wins, label="A wins")
    plt.barh(y, draws, left=wins, label="draws")
    plt.barh(y, losses, left=[w + d for w, d in zip(wins, draws)], label="B wins")
    plt.yticks(list(y), labels, fontsize=7)
    plt.gca().invert_yaxis()
    plt.xlabel("% of games")
    plt.title("Tournament results (agent A vs agent B)")
    plt.legend(loc="lower right", fontsize=7)
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--benchmark", default="results/benchmark.csv")
    parser.add_argument("--tournament", default="results/tournament.csv")
    parser.add_argument("--outdir", default="results")
    args = parser.parse_args()
    nodes_by_depth(args.benchmark, f"{args.outdir}/nodes_by_depth.png")
    win_rate_by_depth(args.tournament, f"{args.outdir}/win_rate_by_depth.png")
    head_to_head(args.tournament, f"{args.outdir}/head_to_head.png")
    print(f"saved 3 charts in {args.outdir}/")


if __name__ == "__main__":
    main()
