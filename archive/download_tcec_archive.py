from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from crawler.archive import download_archive

OUTPUT = ROOT / "data" / "tcec"


def main():

    print("=" * 70)
    print("TCEC ARCHIVE DOWNLOADER")
    print("=" * 70)
    print()

    downloaded = 0
    skipped = 0
    failed = 0

    # Seasons
    for i in range(1, 31):

        filename = f"TCEC_Season_{i}_full.pgn.zip"

        if (OUTPUT / filename).exists():
            print(f"✓ {filename} já existe.")
            skipped += 1
            continue

        result = download_archive(filename, OUTPUT)

        if result is None:
            failed += 1
        else:
            downloaded += 1

    # Cups
    for i in range(1, 17):

        filename = f"TCEC_Cup_{i}_full.pgn.zip"

        if (OUTPUT / filename).exists():
            print(f"✓ {filename} já existe.")
            skipped += 1
            continue

        result = download_archive(filename, OUTPUT)

        if result is None:
            failed += 1
        else:
            downloaded += 1

    # Bonus

    filename = "TCEC_Bonus_full.pgn.zip"

    if (OUTPUT / filename).exists():
        print(f"✓ {filename} já existe.")
        skipped += 1
    else:

        result = download_archive(filename, OUTPUT)

        if result is None:
            failed += 1
        else:
            downloaded += 1

    print()
    print("=" * 70)
    print("Resumo")
    print("=" * 70)
    print(f"Baixados : {downloaded}")
    print(f"Já existiam : {skipped}")
    print(f"Falharam : {failed}")


if __name__ == "__main__":
    main()