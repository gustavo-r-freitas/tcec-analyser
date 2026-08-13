#!/usr/bin/env python3
"""
filter_stockfish_jumps.py

Filtra, a partir de data/results/eval_jumps.json, apenas as partidas em que
o STOCKFISH (qualquer versão/variação de nome) teve eval jumps.

eval_jumps.json é uma lista PLANA de eventos (um por jump). Este script:

  1. Filtra eventos cujo "engine" corresponda a Stockfish (case-insensitive,
     cobre variações como "Stockfish 17", "Stockfish_dev", "Stockfish TCEC").
  2. Agrupa esses eventos por partida (file + game_index).
  3. Enriquece cada partida com os metadados de winning_games.json
     (adversário, resultado, evento/round, data), já que o evento de jump
     não carrega isso.
  4. Ordena as partidas pela quantidade de jumps do Stockfish (desc).
  5. Salva o resultado e imprime um resumo no stdout.

Uso:
    python filter_stockfish_jumps.py
    python filter_stockfish_jumps.py --engine-pattern "stockfish"
    python filter_stockfish_jumps.py --min-jumps 3
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_json(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def build_game_lookup(winning_games: list[dict]) -> dict[tuple[str, int], dict]:
    """
    Mapeia (file, game_index) -> metadados completos da partida
    (winning_games.json), para enriquecer os eventos filtrados.
    """
    lookup: dict[tuple[str, int], dict] = {}
    for entry in winning_games:
        key = (entry["file"], entry["game_index"])
        lookup[key] = entry
    return lookup


def matches_engine_pattern(engine_name, pattern: str) -> bool:
    if not engine_name:
        return False
    return pattern.lower() in engine_name.lower()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Filtra partidas em que o Stockfish teve eval jumps."
    )
    parser.add_argument(
        "--eval-jumps",
        type=Path,
        default=ROOT / "data" / "results" / "eval_jumps.json",
        help="Caminho para o eval_jumps.json gerado pelo find_eval_jumps.py",
    )
    parser.add_argument(
        "--winning-games",
        type=Path,
        default=ROOT / "data" / "filtered" / "winning_games.json",
        help="Caminho para o winning_games.json gerado pelo filter_games.py",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "data" / "results" / "stockfish_eval_jumps.json",
        help="Caminho do JSON de saída com as partidas filtradas",
    )
    parser.add_argument(
        "--engine-pattern",
        type=str,
        default="stockfish",
        help="Substring (case-insensitive) usada para identificar o Stockfish no nome da engine",
    )
    parser.add_argument(
        "--min-jumps",
        type=int,
        default=1,
        help="Número mínimo de jumps do Stockfish para a partida entrar no resultado",
    )
    args = parser.parse_args()

    eval_jumps = load_json(args.eval_jumps)
    winning_games = load_json(args.winning_games)
    game_lookup = build_game_lookup(winning_games)

    stockfish_events = [
        event
        for event in eval_jumps
        if matches_engine_pattern(event.get("engine"), args.engine_pattern)
    ]

    print(f"Total de eventos em {args.eval_jumps.name}: {len(eval_jumps)}")
    print(f"Eventos do Stockfish (padrão='{args.engine_pattern}'): {len(stockfish_events)}")

    # Agrupa por partida
    games: dict[tuple[str, int], dict] = {}
    for event in stockfish_events:
        key = (event["file"], event["game_index"])
        if key not in games:
            meta = game_lookup.get(key, {})
            games[key] = {
                "file": event["file"],
                "game_index": event["game_index"],
                "white": meta.get("white"),
                "black": meta.get("black"),
                "result": meta.get("result"),
                "event": meta.get("event"),
                "round": meta.get("round"),
                "date": meta.get("date"),
                "stockfish_engine": event["engine"],
                "stockfish_side": event["side"],
                "num_jumps": 0,
                "jumps": [],
            }
        games[key]["num_jumps"] += 1
        games[key]["jumps"].append(
            {
                "ply": event["ply"],
                "uci": event["uci"],
                "eval_before": event["eval_before"],
                "eval_after": event["eval_after"],
                "delta": event["delta"],
            }
        )

    filtered_games = [g for g in games.values() if g["num_jumps"] >= args.min_jumps]
    filtered_games.sort(key=lambda g: g["num_jumps"], reverse=True)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as f:
        json.dump(filtered_games, f, ensure_ascii=False, indent=2)

    print()
    print(f"Partidas com >= {args.min_jumps} jump(s) do Stockfish: {len(filtered_games)}")
    print(f"Salvo em: {args.output}")
    print()
    print("Top 10 partidas por número de jumps:")
    print("-" * 60)
    for game in filtered_games[:10]:
        print(
            f"{game['num_jumps']} jumps | {game['white']} vs {game['black']} "
            f"| {game['event']} | {game['file']} #{game['game_index']}"
        )


if __name__ == "__main__":
    main()