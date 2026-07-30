import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = ROOT / "raw" / "engine_games.txt"
OUTPUT_FILE = ROOT / "datasets" / "engine_games.json"


def normalize_player(name: str):
    return name.strip()


def main():

    text = RAW_FILE.read_text(encoding="utf8")

    games = []

    pattern = re.compile(
        r"([A-Za-z0-9 .+\-']+?)\s+vs\s+([A-Za-z0-9 .+\-']+?),\s*(\d{4})"
    )

    for match in pattern.finditer(text):

        white = normalize_player(match.group(1))
        black = normalize_player(match.group(2))
        year = int(match.group(3))

        games.append(
            {
                "title": f"{white} vs {black}",
                "query": f"{white} {black} {year}",
                "white": white,
                "black": black,
                "year": year,
                "downloaded": False,
                "filename": None,
            }
        )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf8") as f:
        json.dump(games, f, indent=4, ensure_ascii=False)

    print(f"Encontradas {len(games)} partidas.")
    print(f"Salvo em {OUTPUT_FILE}")


if __name__ == "__main__":
    main()