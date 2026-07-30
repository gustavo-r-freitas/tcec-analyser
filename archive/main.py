from downloader import (
    search_games,
    print_results,
    choose_game,
    download_game,
)

from aliases import resolve_query


def main():

    print("=" * 60)
    print("        CLASSIC CHESS DOWNLOADER")
    print("=" * 60)
    print()

    query = input("Pesquisar partida: ")

    # Traduz apelidos ("Opera Game" -> "Morphy Isouard")
    query = resolve_query(query)

    print(f"\nPesquisando por: {query}\n")

    results = search_games(query)

    if not results:
        print("Nenhuma partida encontrada.")
        return

    print_results(results)

    game = choose_game(results)

    download_game(game)


if __name__ == "__main__":
    main()