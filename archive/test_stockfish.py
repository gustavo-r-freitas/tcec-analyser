import chess

from beauty.stockfish import analyse_position

board = chess.Board()

info = analyse_position(board)

print(info["score"])