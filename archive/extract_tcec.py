from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent.parent

INPUT = ROOT / "data" / "tcec"
OUTPUT = INPUT / "pgn"

OUTPUT.mkdir(parents=True, exist_ok=True)


def main():

    files = sorted(INPUT.glob("*.zip"))

    print("=" * 70)
    print("TCEC EXTRACTOR")
    print("=" * 70)
    print()

    extracted = 0
    skipped = 0
    failed = 0

    for zip_path in files:

        out_file = OUTPUT / zip_path.with_suffix("").name

        print(zip_path.name)

        if out_file.exists():
            print("   ✓ já extraído")
            skipped += 1
            continue

        try:

            with zipfile.ZipFile(zip_path) as archive:

                members = archive.namelist()

                if not members:
                    print("   ✗ zip vazio")
                    failed += 1
                    continue

                member = members[0]

                with archive.open(member) as src:
                    out_file.write_bytes(src.read())

            print("   ✓ OK")
            extracted += 1

        except Exception as e:

            print(f"   ✗ {e}")
            failed += 1

    print()
    print("=" * 70)
    print("Resumo")
    print("=" * 70)
    print(f"Extraídos : {extracted}")
    print(f"Ignorados : {skipped}")
    print(f"Falharam  : {failed}")


if __name__ == "__main__":
    main()