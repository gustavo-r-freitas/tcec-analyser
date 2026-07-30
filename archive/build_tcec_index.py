from pathlib import Path
import json
import chess.pgn

ROOT = Path(__file__).resolve().parent.parent

PGN_DIR = ROOT / "data" / "tcec" / "pgn"
OUTPUT = ROOT / "datasets" / "tcec_index.json"


def main():

    games = []

    files = sorted(PGN_DIR.glob("*.pgn"))

    print("=" * 70)
    print("BUILDING TCEC INDEX")
    print("=" * 70)

    total_games = 0

    for pgn_file in files:

        print(f"\n{pgn_file.name}")

        count = 0

        with open(pgn_file, encoding="utf8", errors="ignore") as f:

            while True:

                game = chess.pgn.read_game(f)

                if game is None:
                    break

                board = game.board()
                moves = 0

                for move in game.mainline_moves():
                    board.push(move)
                    moves += 1

                headers = game.headers

                games.append({
                    "file": pgn_file.name,
                    "index": count,
                    "event": headers.get("Event"),
                    "site": headers.get("Site"),
                    "date": headers.get("Date"),
                    "round": headers.get("Round"),
                    "white": headers.get("White"),
                    "black": headers.get("Black"),
                    "result": headers.get("Result"),
                    "eco": headers.get("ECO"),
                    "opening": headers.get("Opening"),
                    "moves": moves,
                })

                count += 1
                total_games += 1

        print(f"   {count} partidas")

    OUTPUT.parent.mkdir(exist_ok=True)

    with open(OUTPUT, "w", encoding="utf8") as f:
        json.dump(games, f, indent=2, ensure_ascii=False)

    print()
    print("=" * 70)
    print(f"{total_games} partidas indexadas.")
    print(f"Salvo em {OUTPUT}")


if __name__ == "__main__":
    main()  