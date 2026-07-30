from pathlib import Path
import sys
import chess.pgn

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from beauty.material import is_material_sacrifice

PGN = ROOT / "data" / "human" / "pgn" / "Fischer_Robert_James_vs_Byrne_Donald_1963.pgn"

with open(PGN, encoding="utf8") as f:
    game = chess.pgn.read_game(f)

board = game.board()

for ply, move in enumerate(game.mainline_moves(), start=1):

    info = is_material_sacrifice(board, move)

    print(
        f"{ply:3d} "
        f"{move.uci():8} "
        f"loss={info['player_loss']:4d} "
        f"sac={info['is_sacrifice']}"
    )

    board.push(move)