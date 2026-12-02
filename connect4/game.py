"""Play a full game between two agents."""

from .board import Board, P1, P2


def play_game(agent1, agent2, show=False):
    """Play one game; agent1 moves first. Returns 1 or 2 for the winner, 0 for a draw."""
    board = Board()
    agents = {P1: agent1, P2: agent2}
    while True:
        col = agents[board.current].choose(board)   # ask whoever's turn it is
        board.play(col)
        if show:
            print(board, "\n")
        result = board.winner()
        if result is not None:                      # someone won, or it's a draw
            return result