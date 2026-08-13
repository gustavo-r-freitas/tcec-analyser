from pathlib import Path
import json
import chess.pgn

ROOT = Path(__file__).resolve().parent.parent

PGN_DIR = ROOT / "data" / "raw" / "tcecgames" / "master-archive"

OUTPUT = ROOT / "data" / "filtered" / "winning_games.json"

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

games = []

pgn_files = sorted(PGN_DIR.rglob("*.pgn"))

print(f"\nEncontrados {len(pgn_files)} arquivos PGN.\n")

for pgn_path in pgn_files:

    print(f"Lendo {pgn_path.relative_to(ROOT)}")

    with open(
        pgn_path,
        encoding="utf-8",
        errors="ignore",
    ) as f:

        game_index = 0

        while True:

            game = chess.pgn.read_game(f)

            if game is None:
                break

            game_index += 1

            headers = game.headers

            result = headers.get("Result", "")

            if result == "1/2-1/2":
                continue

            games.append({

                "file": str(
                    pgn_path.relative_to(ROOT)
                ),

                "game_index": game_index,

                "event": headers.get("Event"),

                "site": headers.get("Site"),

                "round": headers.get("Round"),

                "date": headers.get("Date"),

                "white": headers.get("White"),

                "black": headers.get("Black"),

                "result": result,

                "eco": headers.get("ECO"),

                "opening": headers.get("Opening"),

                "variation": headers.get("Variation"),

                "termination": headers.get("Termination"),

                "fen": headers.get("FEN"),

            })

print()

print(f"Partidas decisivas encontradas: {len(games)}")

with open(
    OUTPUT,
    "w",
    encoding="utf-8",
) as f:

    json.dump(
        games,
        f,
        indent=2,
        ensure_ascii=False,
    )

print()

print(f"Arquivo salvo em:\n{OUTPUT}")