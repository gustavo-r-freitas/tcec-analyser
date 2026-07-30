from pathlib import Path
import sys

# Permite importar downloader.py da raiz
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from downloader import search_games


MISSING = {
    "The Immortal Draw": [
        "Karl Hamppe Philipp Meitner 1872",
        "Hamppe Meitner",
        "Karl Hamppe",
        "Philipp Meitner",
    ],

    "The Ukrainian Immortal": [
        "Efim Korchmar Yevsei Polyak 1937",
        "Korchmar Polyak",
        "Efim Korchmar",
        "Yevsei Polyak",
    ],

    "The Last Round": [
        "Charousek Wollner 1893",
        "Rudolf Charousek",
        "J Wollner",
    ],

    "Yusupov's Immortal": [
        "Ivanchuk Yusupov 1991",
        "Ivanchuk Artur Yusupov",
        "Ivanchuk Jussupow",
        "Artur Yusupov",
    ],

    "Petrov's Immortal": [
        "F A Hoffmann Petrov 1844",
        "Hoffmann Petrov",
        "Hoffmann Petroff",
        "Alexander Petrov",
    ],

    "The Correspondence Immortal": [
        "Estrin Berliner 1965",
        "Yakov Estrin Hans Berliner",
        "Estrin",
        "Hans Berliner",
    ],

    "Najdorf's Immortal": [
        "Glucksberg Najdorf 1930",
        "Glucksberg Miguel Najdorf",
        "Miguel Najdorf",
        "Najdorf",
    ],

    "The Immortal that never took place": [
        "R Steel R Macdonald Ross 1884",
        "Steel Ross",
        "Macdonald Ross",
        "R Steel",
    ],

    "The Immortal Overprotection Game": [
        "Nimzowitsch Systemsson 1927",
        "Aron Nimzowitsch",
        "Systemsson",
    ],

    "The Immortal Queen Offers": [
        "E Z Adams Torre 1920",
        "Edgar Adams Carlos Torre",
        "Carlos Torre",
        "E Z Adams",
    ],
}


def print_results(results):

    for i, game in enumerate(results[:5], start=1):

        print(f"\n[{i}]")
        print(f"Brancas : {game['white']}")
        print(f"Pretas  : {game['black']}")
        print(f"Data    : {game['date']}")
        print(f"Evento  : {game['event']}")
        print(f"Abertura: {game.get('opening', '-')}")
        print(f"ECO     : {game.get('eco', '-')}")
        print("-" * 60)


def main():

    for title, queries in MISSING.items():

        print("\n" + "=" * 80)
        print(title)
        print("=" * 80)

        found = False

        for query in queries:

            print(f"\nTentando: {query}")

            try:
                results = search_games(query)

                if results:

                    print(f"\n✅ Encontrado usando: {query}")
                    print_results(results)

                    found = True
                    break

                else:
                    print("Nenhum resultado.")

            except Exception as e:
                print(e)

        if not found:
            print("\n❌ Não existe na API (ou não foi encontrado).")


if __name__ == "__main__":
    main()