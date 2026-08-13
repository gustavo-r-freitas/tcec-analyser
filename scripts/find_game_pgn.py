#!/usr/bin/env python3
"""
find_game_pgn.py

Recebe um cabeçalho no formato:

    Stockfish_15_3k vs M4sseur 1.0 | TCEC Season 26 - 4k Testing

e devolve o PGN ORIGINAL (texto bruto, exatamente como está no arquivo fonte,
incluindo todos os comentários wv=..., clocks, etc.) daquela partida.

Como funciona
--------------
1. Faz o parsing do cabeçalho em (white, black, event).
2. Procura em winning_games.json a(s) entrada(s) que batem com white/black/event
   (comparação case-insensitive).
3. Se houver mais de uma partida com esse mesmo confronto+evento (ex: várias
   rodadas do mesmo swiss), lista os candidatos numerados e PERGUNTA
   interativamente qual você quer (digite o número). Também dá pra pular
   essa pergunta usando --round, --date, --game-index ou --file de antemão.
4. Uma vez resolvida a partida, abre o arquivo PGN, avança até o game_index
   certo (mesma indexação 1-based e mesmo critério do filter_games.py) e
   copia o texto BRUTO daquele bloco (headers + movetext), sem reformatar.
5. Salva em data/results/pgns/<slug>.pgn e imprime o caminho.

Uso:
    python find_game_pgn.py "Stockfish_15_3k vs M4sseur 1.0 | TCEC Season 26 - 4k Testing"

    # Desambiguar quando há mais de um confronto igual:
    python find_game_pgn.py "... | ..." --round 3
    python find_game_pgn.py "... | ..." --game-index 42 --file data/raw/tcecgames/master-archive/TCEC_Season_26_-_4k_Testing.pgn

    # Só imprimir no terminal, sem salvar arquivo:
    python find_game_pgn.py "... | ..." --print --no-save
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import chess.pgn

ROOT = Path(__file__).resolve().parent.parent

HEADER_PATTERN = re.compile(r"^\s*(.+?)\s+vs\s+(.+?)\s*\|\s*(.+?)\s*$")


def parse_header(header: str) -> tuple[str, str, str]:
    match = HEADER_PATTERN.match(header)
    if not match:
        raise ValueError(
            "Não consegui interpretar o cabeçalho. Formato esperado: "
            "'White vs Black | Event'"
        )
    white, black, event = match.groups()
    return white.strip(), black.strip(), event.strip()


def load_json(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def find_candidates(
    winning_games: list[dict], white: str, black: str, event: str
) -> list[dict]:
    white_l, black_l, event_l = white.lower(), black.lower(), event.lower()
    return [
        entry
        for entry in winning_games
        if (entry.get("white") or "").lower() == white_l
        and (entry.get("black") or "").lower() == black_l
        and (entry.get("event") or "").lower() == event_l
    ]


def extract_raw_pgn(pgn_path: Path, target_game_index: int) -> str | None:
    """
    Varre o arquivo sequencialmente, contando game_index como o
    filter_games.py (1-based, incrementa mesmo para partidas depois
    descartadas por serem empate), e retorna o texto BRUTO exato do
    bloco correspondente ao target_game_index.
    """
    with pgn_path.open("r", encoding="utf-8", errors="ignore") as f:
        game_index = 0
        while True:
            start_pos = f.tell()
            game = chess.pgn.read_game(f)
            if game is None:
                return None

            end_pos = f.tell()
            game_index += 1

            if game_index == target_game_index:
                f.seek(start_pos)
                return f.read(end_pos - start_pos)


def slugify(text: str) -> str:
    text = re.sub(r"[^\w\-]+", "_", text, flags=re.UNICODE)
    return re.sub(r"_+", "_", text).strip("_")


def choose_candidate_interactively(candidates: list[dict]) -> dict | None:
    """
    Lista as partidas ambíguas numeradas e pede ao usuário para digitar o
    número correspondente. Retorna None se o usuário cancelar (0, vazio,
    Ctrl+C ou Ctrl+D).
    """
    print(f"\n{len(candidates)} partidas batem com esse confronto+evento:\n")
    for i, c in enumerate(candidates, start=1):
        print(
            f"  [{i}] round={c.get('round')!r}  date={c.get('date')!r}  "
            f"game_index={c.get('game_index')}  file={c.get('file')}"
        )
    print(f"  [0] cancelar")

    while True:
        try:
            raw = input(f"\nDigite o número da partida desejada (1-{len(candidates)}, ou 0 para cancelar): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return None

        if raw == "0" or raw == "":
            return None

        if not raw.isdigit():
            print("Entrada inválida, digite apenas o número.")
            continue

        choice = int(raw)
        if 1 <= choice <= len(candidates):
            return candidates[choice - 1]

        print(f"Número fora do intervalo (1-{len(candidates)}).")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Devolve o PGN original de uma partida a partir de um cabeçalho 'White vs Black | Event'."
    )
    parser.add_argument(
        "header",
        type=str,
        help="Cabeçalho no formato 'White vs Black | Event'",
    )
    parser.add_argument(
        "--winning-games",
        type=Path,
        default=ROOT / "data" / "filtered" / "winning_games.json",
        help="Caminho para winning_games.json",
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=ROOT,
        help="Raiz do projeto, usada para resolver entry['file']",
    )
    parser.add_argument("--round", type=str, default=None, help="Desambiguar por round")
    parser.add_argument("--date", type=str, default=None, help="Desambiguar por date")
    parser.add_argument(
        "--game-index",
        type=int,
        default=None,
        help="Desambiguar (ou forçar) diretamente pelo game_index",
    )
    parser.add_argument(
        "--file",
        type=str,
        default=None,
        help="Desambiguar (ou forçar) diretamente pelo caminho do arquivo (campo 'file')",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "data" / "results" / "pgns",
        help="Diretório onde salvar o .pgn extraído",
    )
    parser.add_argument("--print", dest="do_print", action="store_true", help="Imprime o PGN no terminal")
    parser.add_argument("--no-save", dest="do_save", action="store_false", help="Não salva o arquivo .pgn")
    args = parser.parse_args()

    white, black, event = parse_header(args.header)
    print(f"Procurando: White='{white}' Black='{black}' Event='{event}'")

    winning_games = load_json(args.winning_games)
    candidates = find_candidates(winning_games, white, black, event)

    if args.round:
        candidates = [c for c in candidates if str(c.get("round")) == args.round]
    if args.date:
        candidates = [c for c in candidates if c.get("date") == args.date]
    if args.game_index is not None:
        candidates = [c for c in candidates if c.get("game_index") == args.game_index]
    if args.file:
        candidates = [c for c in candidates if c.get("file") == args.file]

    if not candidates:
        print("Nenhuma partida encontrada com esses critérios.")
        return

    if len(candidates) > 1:
        entry = choose_candidate_interactively(candidates)
        if entry is None:
            print("Cancelado.")
            return
    else:
        entry = candidates[0]
    pgn_path = args.project_root / entry["file"]

    if not pgn_path.exists():
        print(f"[ERRO] arquivo não encontrado: {pgn_path}")
        return

    raw_pgn = extract_raw_pgn(pgn_path, entry["game_index"])
    if raw_pgn is None:
        print(f"[ERRO] game_index {entry['game_index']} não encontrado em {pgn_path}")
        return

    if args.do_print:
        print()
        print(raw_pgn)

    if args.do_save:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        filename = slugify(f"{white}_vs_{black}_{event}_{entry['game_index']}") + ".pgn"
        out_path = args.output_dir / filename
        out_path.write_text(raw_pgn, encoding="utf-8")
        print(f"\nSalvo em: {out_path}")


if __name__ == "__main__":
    main()