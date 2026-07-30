from pathlib import Path
import json
import chess.pgn

ROOT = Path(__file__).resolve().parent.parent

INDEX = ROOT / "datasets" / "tcec_index.json"
PGN_DIR = ROOT / "data" / "tcec" / "pgn"
OUTPUT = ROOT / "analysis" / "extracted"

OUTPUT.mkdir(parents=True, exist_ok=True)


def extract(game_id: int):

    with open(INDEX, encoding="utf8") as f:
        index = json.load(f)

    if game_id < 0 or game_id >= len(index):
        raise ValueError("ID inválido.")

    info = index[game_id]

    file = PGN_DIR / info["file"]

    wanted = info["index"]

    with open(file, encoding="utf8", errors="ignore") as f:

        current = 0

        while True:

            game = chess.pgn.read_game(f)

            if game is None:
                break

            if current == wanted:

                out = OUTPUT / f"game_{game_id}.pgn"

                with open(out, "w", encoding="utf8") as g:
                    exporter = chess.pgn.FileExporter(g)
                    game.accept(exporter)

                return out

            current += 1

    raise RuntimeError("Partida não encontrada.")


def main():

    print("=" * 60)
    print("TCEC GAME EXTRACTOR")
    print("=" * 60)

    game_id = int(input("Game id: "))

    path = extract(game_id)

    print()
    print("Extraída com sucesso:")
    print(path)


if __name__ == "__main__":
    main()