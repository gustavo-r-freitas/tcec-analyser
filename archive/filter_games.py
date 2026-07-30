from pathlib import Path

import chess.pgn


ROOT = Path(__file__).resolve().parent.parent

INPUT_DIR = ROOT / "data" / "tcec" / "pgn"
OUTPUT_DIR = ROOT / "data" / "tcec" / "filtered"

OUTPUT_FILE = OUTPUT_DIR / "tcec_decisive_games.pgn"


def main() -> None:

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    pgn_files = sorted(INPUT_DIR.glob("*.pgn"))

    if not pgn_files:
        print(f"Nenhum arquivo PGN encontrado em: {INPUT_DIR}")
        return

    total = 0
    white_wins = 0
    black_wins = 0
    draws = 0
    unknown = 0
    parse_errors = 0

    print("=" * 70)
    print("FILTRANDO PARTIDAS DECISIVAS DO TCEC")
    print("=" * 70)
    print(f"Arquivos encontrados: {len(pgn_files)}")
    print()

    with open(OUTPUT_FILE, "w", encoding="utf-8") as output:

        for pgn_file in pgn_files:

            file_total = 0
            file_decisive = 0

            print(f"Lendo: {pgn_file.name}")

            with open(
                pgn_file,
                "r",
                encoding="utf-8",
                errors="replace",
            ) as source:

                while True:

                    try:
                        game = chess.pgn.read_game(source)

                    except Exception as error:
                        parse_errors += 1
                        print(f"   Erro ao ler partida: {error}")
                        continue

                    if game is None:
                        break

                    total += 1
                    file_total += 1

                    result = game.headers.get("Result", "*")

                    if result == "1-0":
                        white_wins += 1
                        file_decisive += 1

                    elif result == "0-1":
                        black_wins += 1
                        file_decisive += 1

                    elif result == "1/2-1/2":
                        draws += 1
                        continue

                    else:
                        unknown += 1
                        continue

                    exporter = chess.pgn.FileExporter(output)
                    game.accept(exporter)

            print(
                f"   Partidas: {file_total} | "
                f"Decisivas: {file_decisive}"
            )

    decisive = white_wins + black_wins

    print()
    print("=" * 70)
    print("RESUMO")
    print("=" * 70)
    print(f"Total de partidas       : {total}")
    print(f"Vitórias das brancas    : {white_wins}")
    print(f"Vitórias das pretas     : {black_wins}")
    print(f"Partidas decisivas      : {decisive}")
    print(f"Empates                  : {draws}")
    print(f"Resultados desconhecidos: {unknown}")
    print(f"Erros de leitura         : {parse_errors}")

    if total > 0:
        percentage = decisive / total * 100
        print(f"Percentual decisivo      : {percentage:.2f}%")

    print()
    print("Arquivo criado:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    main()