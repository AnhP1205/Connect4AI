"""Play Connect Four against the AI in the terminal.

    python play.py                    # you go first, AI = alpha-beta depth 6, H2
    python play.py --second           # the AI goes first
    python play.py --depth 4 --h1     # weaker AI: depth 4, win/loss only
"""

import argparse

from connect4.board import Board, P1, P2
from connect4.agents import MinimaxAgent
from connect4.heuristics import h2, no_heuristic


def ask_move(board):
    """Ask the human for a column until they type a legal one. Returns None to quit."""
    while True:
        text = input(f"Your move {board.legal_moves()} (q to quit): ").strip().lower()
        if text in ("q", "quit"):
            return None
        if text.isdigit() and int(text) in board.legal_moves():
            return int(text)
        print("  That column isn't legal. Pick one of the numbers shown.")
