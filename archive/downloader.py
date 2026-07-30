import os
import requests

BASE_URL = "https://classicchess.com/api/v1"


def search_games(query: str, page_size=10):
    """
    Pesquisa partidas no banco histórico do Classic Chess.
    Retorna uma lista de partidas.
    """

    response = requests.get(
        f"{BASE_URL}/games/",
        params={
            "q": query,
            "page_size": page_size
        }
    )

    response.raise_for_status()

    data = response.json()

    return data["results"]


def get_game_details(token: str):
    """
    Obtém todos os detalhes de uma partida,
    incluindo o PGN completo.
    """

    response = requests.get(
        f"{BASE_URL}/games/{token}/"
    )

    response.raise_for_status()

    return response.json()


def print_game(game, index):

    print("═" * 70)

    print(f"[{index}]")
    print()

    print(f"Brancas : {game['white']}")
    print(f"Pretas  : {game['black']}")
    print()

    print(f"Evento  : {game['event']}")
    print(f"Data    : {game['date']}")
    print()

    print(f"Abertura: {game.get('opening', 'Desconhecida')}")
    print(f"ECO     : {game.get('eco', '-')}")
    print()

    print(
        f"ELO     : "
        f"{game.get('white_elo', '?')} × "
        f"{game.get('black_elo', '?')}"
    )

    print(f"Lances  : {game.get('move_count', '?')}")
    print(f"Resultado: {game['result']}")

    print()

    if "pgn" in game:

        moves = game["pgn"].split("\n")[-1]

        preview = " ".join(moves.split()[:20])

        print("Primeiros lances:")

        print(preview)

    print()

    print("═" * 70)
    print()


def print_results(results):

    for i, game in enumerate(results, start=1):

        details = get_game_details(game["token"])

        print_game(details, i)


def choose_game(results):

    while True:

        try:

            choice = int(input("Escolha uma partida: "))

            if 1 <= choice <= len(results):
                return results[choice - 1]

        except ValueError:
            pass

        print("Escolha inválida.\n")


def download_game(game):

    token = game["token"]

    response = requests.get(
        f"{BASE_URL}/games/{token}/pgn/"
    )

    response.raise_for_status()

    os.makedirs("data/human/pgn", exist_ok=True)

    filename = (
        f"{game['white']}_vs_{game['black']}_{game['year']}.pgn"
    )

    filename = (
        filename
        .replace(",", "")
        .replace(" ", "_")
        .replace("/", "-")
        .replace(":", "-")
    )

    path = os.path.join("data", "human", "pgn", filename)

    with open(path, "w", encoding="utf-8") as file:
        file.write(response.text)

    print(f"\n✓ Partida salva em:\n{path}\n")

    # <<< IMPORTANTE
    return filename