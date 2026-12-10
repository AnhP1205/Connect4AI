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


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--depth", type=int, default=6, help="AI search depth (default 6)")
    parser.add_argument("--h1", action="store_true", help="use H1 (win/loss only) instead of H2")
    parser.add_argument("--second", action="store_true", help="let the AI move first")
    args = parser.parse_args()

    evaluate, label = (no_heuristic, "h1") if args.h1 else (h2, "h2")
    ai = MinimaxAgent(depth=args.depth, evaluate=evaluate, alphabeta=True, ordering=True, label=label)
    human = P2 if args.second else P1
    print(f"You are {'X' if human == P1 else 'O'}. AI: {ai.name}\n")

    board = Board()
    print(board, "\n")
    while board.winner() is None:
        if board.current == human:
            col = ask_move(board)
            if col is None:
                print("Bye!")
                return
        else:
            col = ai.choose(board)
            print(f"AI plays column {col} ({ai.nodes} positions searched)")
        board.play(col)
        print(board, "\n")

    result = board.winner()
    if result == 0:
        print("Draw!")
    elif result == human:
        print("You win!")
    else:
        print("The AI wins.")


if __name__ == "__main__":
    main()
