import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = ROOT / "raw" / "immortal_games.txt"
OUTPUT_FILE = ROOT / "datasets" / "immortal_games.json"


def normalize_player(name: str):
    return (
        name.replace("A ", "")
        .replace("R ", "")
        .replace("J ", "")
        .replace("G ", "")
        .replace("F ", "")
        .replace("M ", "")
        .replace("V ", "")
        .replace("O ", "")
        .replace("E ", "")
        .replace("P ", "")
        .replace("H ", "")
        .replace("S ", "")
        .strip()
    )


def main():

    text = RAW_FILE.read_text(encoding="utf8")

    lines = [l.strip() for l in text.splitlines()]

    games = []

    i = 0

    while i < len(lines):

        line = lines[i]

        # procura por:
        # Nome vs Nome, 1999
        if " vs " in line and re.search(r"\d{4}", line):

            players = line.split(",")

            left = players[0]

            year = players[-1].strip()

            white, black = [x.strip() for x in left.split(" vs ")]

            white = normalize_player(white)
            black = normalize_player(black)

            games.append(
                {
                    "title": f"{white} vs {black}",
                    "query": f"{white} {black} {year}",
                    "white": white,
                    "black": black,
                    "year": int(year),
                }
            )

        i += 1

    OUTPUT_FILE.parent.mkdir(exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf8") as f:
        json.dump(games, f, indent=2, ensure_ascii=False)

    print(f"{len(games)} partidas salvas em {OUTPUT_FILE}")


if __name__ == "__main__":
    main()