from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent

OUT = ROOT / "data" / "engines" / "tcec"

OUT.mkdir(parents=True, exist_ok=True)

FILES = {
    "Season20.pgn":
    "https://tcec-chess.com/archive/Season20.pgn",

    "Season21.pgn":
    "https://tcec-chess.com/archive/Season21.pgn",

    "Season22.pgn":
    "https://tcec-chess.com/archive/Season22.pgn",

    "Season23.pgn":
    "https://tcec-chess.com/archive/Season23.pgn",

    "Season24.pgn":
    "https://tcec-chess.com/archive/Season24.pgn",
}


for name, url in FILES.items():

    path = OUT / name

    if path.exists():
        print(f"✓ {name}")
        continue

    print(f"Baixando {name}...")

    r = requests.get(url)
    r.raise_for_status()

    path.write_bytes(r.content)

print("\nFim.")