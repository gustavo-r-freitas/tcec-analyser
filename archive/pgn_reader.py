import chess.pgn


def read_pgn(file_path):
    """
    Lê uma partida PGN e retorna o objeto Game.
    """

    with open(file_path, "r", encoding="utf-8") as pgn_file:
        game = chess.pgn.read_game(pgn_file)

    return game


def print_game_info(game):
    """
    Imprime os metadados da partida.
    """

    print("\n=== Informações da Partida ===\n")

    print(f"Evento    : {game.headers.get('Event')}")
    print(f"Local     : {game.headers.get('Site')}")
    print(f"Data      : {game.headers.get('Date')}")
    print(f"Brancas   : {game.headers.get('White')}")
    print(f"Pretas    : {game.headers.get('Black')}")
    print(f"Resultado : {game.headers.get('Result')}")