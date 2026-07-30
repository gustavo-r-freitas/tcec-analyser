from pathlib import Path
import json
import sys
import time
import chess.pgn

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from downloader import search_games, download_game

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from downloader import search_games, download_game

DATASET = ROOT / "datasets" / "engine_games.json"
OUTPUT = ROOT / "data" / "engine" / "pgn"

OUTPUT.mkdir(parents=True, exist_ok=True)


def already_downloaded(game):

    white = game["white"].lower()
    black = game["black"].lower()

    for file in OUTPUT.glob("*.pgn"):

        try:
            with open(file, encoding="utf8") as f:
                pgn = chess.pgn.read_game(f)

            if pgn is None:
                continue

            w = pgn.headers.get("White", "").lower()
            b = pgn.headers.get("Black", "").lower()

            if white in w and black in b:
                return True

        except Exception:
            pass

    return False

def main():

    with open(DATASET, encoding="utf8") as f:
        games = json.load(f)

    total = len(games)

    downloaded = 0
    skipped = 0
    failed = 0

    print(f"\nEncontradas {total} partidas.\n")

    for i, game in enumerate(games, start=1):

        print("=" * 70)
        print(f"[{i}/{total}] {game['title']}")

        if already_downloaded(game):
            print("✓ Já existe.")
            skipped += 1
            continue

        try:

            results = search_games(game["query"])

            if not results:
                print("✗ Nenhum resultado.")
                failed += 1
                continue

            result = results[0]

            filename = download_game(result)

            game["downloaded"] = True
            game["filename"] = filename

            with open(DATASET, "w", encoding="utf8") as f:
                json.dump(games, f, indent=4, ensure_ascii=False)

            downloaded += 1

            print("✓ Baixada.")

            time.sleep(0.5)

        except Exception as e:
            print(f"✗ Erro: {e}")
            failed += 1

    print("\n" + "=" * 70)
    print("Resumo")
    print("=" * 70)
    print(f"Baixadas : {downloaded}")
    print(f"Ignoradas: {skipped}")
    print(f"Falharam : {failed}")


if __name__ == "__main__":
    main()