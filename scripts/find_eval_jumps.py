#!/usr/bin/env python3
"""
find_eval_jumps.py

Detecta "eval jumps": momentos em que uma engine, comparada CONSIGO MESMA
(nunca com o adversário), muda significativamente sua avaliação de uma
posição entre duas de suas próprias jogadas consecutivas.

Lógica central
---------------
Cada partida gera DUAS timelines de avaliação independentes:

    white_timeline = [eval_ply1, eval_ply3, eval_ply5, ...]
    black_timeline = [eval_ply2, eval_ply4, eval_ply6, ...]

Um jump só é comparado dentro da MESMA timeline (mesma engine, mesma cor).
Nunca comparamos avaliação das brancas com avaliação das pretas.

Critério de jump:
    abs(eval_before) <= EVAL_ABS_MAX
    abs(eval_after)  <= EVAL_ABS_MAX
    abs(delta)        >= DELTA_MIN

Entrada
-------
- data/filtered/winning_games.json  (gerado pelo filter_games.py)
- PGNs em data/raw/tcecgames/master-archive/

Saída
-----
- data/results/eval_jumps.json  (lista de eventos, formato pedido)
- logs no stdout, um bloco por partida processada
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Optional

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parent.parent

EVAL_ABS_MAX = 2.5
DELTA_MIN = 0.25

WV_PATTERN = re.compile(r"wv=([^\s,;]+)")


def parse_eval(raw_token: str) -> Optional[float]:
    """
    Converte o valor bruto de wv=... em float.

    Mates (M5, -M3, #5, #-5, etc.) viram um valor grande em módulo
    (>= 100.0) para que caiam naturalmente fora do filtro abs(eval) <= 2.5,
    já que uma posição com mate anunciado é, por definição, "já decidida".
    """
    token = raw_token.strip()

    is_mate = "M" in token.upper() or "#" in token
    if is_mate:
        sign = -1.0 if token.startswith("-") else 1.0
        return sign * 100.0

    try:
        return float(token)
    except ValueError:
        return None


def extract_wv(comment: str) -> Optional[float]:
    if not comment:
        return None
    match = WV_PATTERN.search(comment)
    if not match:
        return None
    return parse_eval(match.group(1))


def load_winning_games(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def group_by_file(entries: list[dict]) -> dict[str, list[dict]]:
    """
    Agrupa as entradas por arquivo PGN e ordena por game_index, permitindo
    ler cada arquivo apenas UMA vez (importante: arquivos do master-archive
    costumam conter muitas partidas cada).
    """
    grouped: dict[str, list[dict]] = {}
    for entry in entries:
        grouped.setdefault(entry["file"], []).append(entry)
    for file_entries in grouped.values():
        file_entries.sort(key=lambda e: e["game_index"])
    return grouped


def iter_target_games(pgn_path: Path, wanted_entries: list[dict]):
    """
    Faz uma única varredura sequencial pelo arquivo PGN, produzindo
    (entry, chess.pgn.Game) apenas para os game_index solicitados.
    """
    wanted = list(wanted_entries)  # cópia, vamos consumir
    if not wanted:
        return

    next_target = wanted.pop(0)
    current_index = 0  # 1-indexed, igual ao 01_filter_games.py (incrementa ANTES de filtrar)

    with pgn_path.open("r", encoding="utf-8", errors="replace") as pgn_file:
        while wanted or next_target is not None:
            game = chess.pgn.read_game(pgn_file)
            if game is None:
                break

            current_index += 1

            if next_target is not None and current_index == next_target["game_index"]:
                yield next_target, game
                next_target = wanted.pop(0) if wanted else None


def process_game(
    entry: dict,
    game: chess.pgn.Game,
    eval_abs_max: float = EVAL_ABS_MAX,
    delta_min: float = DELTA_MIN,
) -> tuple[list[dict], int, int]:
    """
    Processa uma partida e retorna:
        (lista_de_eventos, jumps_brancas, jumps_pretas)
    """
    events: list[dict] = []

    white_prev: Optional[float] = None
    black_prev: Optional[float] = None
    white_jumps = 0
    black_jumps = 0

    board = game.board()
    node = game

    ply = 0
    for move in game.mainline_moves():
        ply += 1
        side_is_white = board.turn == chess.WHITE

        node = node.variations[0] if node.variations else None
        comment = node.comment if node is not None else ""
        uci = move.uci()

        board.push(move)

        current_eval = extract_wv(comment)

        if current_eval is not None:
            if side_is_white:
                prev_eval = white_prev
            else:
                prev_eval = black_prev

            if prev_eval is not None:
                delta = current_eval - prev_eval
                if (
                    abs(prev_eval) <= eval_abs_max
                    and abs(current_eval) <= eval_abs_max
                    and abs(delta) >= delta_min
                ):
                    side = "white" if side_is_white else "black"
                    engine = entry["white"] if side_is_white else entry["black"]

                    events.append(
                        {
                            "engine": engine,
                            "side": side,
                            "event": "eval_jump",
                            "file": entry["file"],
                            "game_index": entry["game_index"],
                            "ply": ply,
                            "uci": uci,
                            "eval_before": prev_eval,
                            "eval_after": current_eval,
                            "delta": round(delta, 3),
                        }
                    )

                    if side_is_white:
                        white_jumps += 1
                    else:
                        black_jumps += 1

            if side_is_white:
                white_prev = current_eval
            else:
                black_prev = current_eval

    return events, white_jumps, black_jumps


def log_game_result(
    position: int, total: int, entry: dict, white_jumps: int, black_jumps: int
) -> None:
    print(f"[{position}/{total}]")
    print(f"{entry['white']} vs {entry['black']}")
    print()
    print(f"{entry['white']}:")
    print(f"{white_jumps} jumps")
    print()
    print(f"{entry['black']}:")
    print(f"{black_jumps} jumps")
    print()
    print(f"Total:")
    print(f"{white_jumps + black_jumps}")
    print("-" * 40)


def main() -> None:
    parser = argparse.ArgumentParser(description="Detecta eval jumps por engine no TCEC.")
    parser.add_argument(
        "--winning-games",
        type=Path,
        default=ROOT / "data" / "filtered" / "winning_games.json",
        help="Caminho para o winning_games.json gerado pelo filter_games.py",
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=ROOT,
        help=(
            "Raiz do projeto (mesma usada pelo filter_games.py). "
            "entry['file'] já é relativo a essa raiz, ex: "
            "'data/raw/tcecgames/master-archive/TCEC_Cup_10_Bronze.pgn'."
        ),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "data" / "results" / "eval_jumps.json",
        help="Caminho do JSON de saída com todos os eventos",
    )
    parser.add_argument("--eval-max", type=float, default=EVAL_ABS_MAX)
    parser.add_argument("--delta-min", type=float, default=DELTA_MIN)
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Processa apenas as N primeiras partidas (útil para testes)",
    )
    args = parser.parse_args()

    eval_abs_max = args.eval_max
    delta_min = args.delta_min

    entries = load_winning_games(args.winning_games)
    if args.limit:
        entries = entries[: args.limit]

    total = len(entries)
    grouped = group_by_file(entries)

    all_events: list[dict] = []
    position = 0

    for file_rel_path, file_entries in grouped.items():
        pgn_path = args.project_root / file_rel_path
        if not pgn_path.exists():
            print(f"[AVISO] arquivo não encontrado, pulando: {pgn_path}")
            position += len(file_entries)
            continue

        for entry, game in iter_target_games(pgn_path, file_entries):
            position += 1
            events, white_jumps, black_jumps = process_game(
                entry, game, eval_abs_max, delta_min
            )
            all_events.extend(events)
            log_game_result(position, total, entry, white_jumps, black_jumps)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as f:
        json.dump(all_events, f, ensure_ascii=False, indent=2)

    print()
    print(f"Concluído. {len(all_events)} eventos salvos em {args.output}")


if __name__ == "__main__":
    main()