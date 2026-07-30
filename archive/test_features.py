from pathlib import Path
import sys
import chess.pgn

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from beauty.extractor import extract_features

PGN = ROOT / "data" / "test"  /  "test.pgn"

with open(PGN, encoding="utf8") as f:
    game = chess.pgn.read_game(f)

features = extract_features(game, depth=8)

for f in features:

    if f.tactical["fork"]:

        print()

        print(f"Ply {f.ply}")

        print(f.played)

        print(f.tactical)