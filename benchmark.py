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
