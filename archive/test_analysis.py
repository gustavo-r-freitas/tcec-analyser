from pathlib import Path
import sys
import chess.pgn

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from beauty.stockfish import analyse_game, close
from beauty.sacrifice import detect_sacrifice

PGN = ROOT / "data" / "test" / "test.pgn"

with open(PGN, encoding="utf8") as f:
    game = chess.pgn.read_game(f)

analysis = analyse_game(game, depth = 8)

for move in analysis[:10]:
    print(move)

close()

board = game.board()

for move in game.mainline_moves():

    info = detect_sacrifice(board, move)

    if info["is_sacrifice"]:
        print(move, info)

    board.push(move)