#!/usr/bin/env python3
"""
inspect_pgn_metadata.py

Descobre, a partir dos SEUS arquivos PGN locais, exatamente:

  1. Quais headers PGN existem (Event, Round, TimeControl, etc.) e um
     valor de exemplo de cada.
  2. Quais campos "chave=valor" aparecem dentro dos comentários de lance
     (wv=, d=, mt=, tl=, n=, tb=, etc.) — sem supor nada, só reportando o
     que está lá.
  3. Estatística rápida de profundidade de busca (campo "d=", se existir),
     por arquivo, pra você identificar jogos/eventos de baixa profundidade
     (tipicamente jogos de teste em hardware fraco).

Isso não filtra nada ainda — é só um raio-x dos dados, pra sabermos com
quais campos reais vamos poder montar o filtro de "jogos de teste/hardware
fraco" depois.

Uso:
    # Inspeciona um arquivo específico
    python inspect_pgn_metadata.py --file data/raw/tcecgames/master-archive/TCEC_Season_26_-_4k_Testing.pgn

    # Inspeciona uma amostra de N jogos de TODOS os arquivos (mais rápido)
    python inspect_pgn_metadata.py --sample-per-file 3

    # Inspeciona tudo (pode demorar bastante em 29k+ partidas)
    python inspect_pgn_metadata.py --all
"""

from __future__ import annotations

import argparse
import re
from collections import Counter, defaultdict
from pathlib import Path

import chess.pgn

ROOT = Path(__file__).resolve().parent.parent

# Captura qualquer coisa no padrão "chave=valor" dentro de um comentário,
# sem supor de antemão quais chaves existem.
KV_PATTERN = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)=([^\s,;{}\]]+)")


def iter_pgn_files(pgn_dir: Path):
    yield from sorted(pgn_dir.rglob("*.pgn"))


def inspect_file(
    pgn_path: Path,
    header_keys: Counter,
    header_examples: dict,
    comment_keys: Counter,
    comment_examples: dict,
    depth_stats: dict,
    max_games: int | None,
) -> int:
    games_read = 0
    depths_this_file: list[int] = []

    with pgn_path.open("r", encoding="utf-8", errors="ignore") as f:
        while True:
            if max_games is not None and games_read >= max_games:
                break

            game = chess.pgn.read_game(f)
            if game is None:
                break
            games_read += 1

            for key, value in game.headers.items():
                header_keys[key] += 1
                header_examples.setdefault(key, value)

            node = game
            for _move in game.mainline_moves():
                node = node.variations[0] if node.variations else None
                comment = node.comment if node is not None else ""
                if not comment:
                    continue

                for key, value in KV_PATTERN.findall(comment):
                    comment_keys[key] += 1
                    comment_examples.setdefault(key, value)

                    if key == "d":
                        try:
                            depths_this_file.append(int(value))
                        except ValueError:
                            pass

    if depths_this_file:
        depth_stats[str(pgn_path.relative_to(ROOT))] = {
            "min": min(depths_this_file),
            "max": max(depths_this_file),
            "avg": sum(depths_this_file) / len(depths_this_file),
            "n": len(depths_this_file),
        }

    return games_read


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inspeciona headers e campos de comentário reais dos PGNs do TCEC."
    )
    parser.add_argument(
        "--pgn-dir",
        type=Path,
        default=ROOT / "data" / "raw" / "tcecgames" / "master-archive",
    )
    parser.add_argument("--file", type=Path, default=None, help="Inspecionar só este arquivo")
    parser.add_argument(
        "--sample-per-file",
        type=int,
        default=None,
        help="Ler só as N primeiras partidas de cada arquivo (mais rápido)",
    )
    parser.add_argument(
        "--all", action="store_true", help="Ler todas as partidas de todos os arquivos (lento)"
    )
    parser.add_argument(
        "--max-files", type=int, default=None, help="Limitar a quantos arquivos processar"
    )
    args = parser.parse_args()

    if args.file:
        files = [args.file]
    else:
        files = list(iter_pgn_files(args.pgn_dir))
        if args.max_files:
            files = files[: args.max_files]

    max_games = None if args.all else (args.sample_per_file or 5)

    header_keys: Counter = Counter()
    header_examples: dict = {}
    comment_keys: Counter = Counter()
    comment_examples: dict = {}
    depth_stats: dict = {}

    total_games = 0
    for i, pgn_path in enumerate(files, start=1):
        print(f"[{i}/{len(files)}] {pgn_path.name}", end="\r")
        total_games += inspect_file(
            pgn_path,
            header_keys,
            header_examples,
            comment_keys,
            comment_examples,
            depth_stats,
            max_games,
        )

    print()
    print(f"\nPartidas lidas: {total_games} (de {len(files)} arquivo(s))\n")

    print("=" * 60)
    print("HEADERS PGN encontrados (chave: em quantas partidas | exemplo)")
    print("=" * 60)
    for key, count in header_keys.most_common():
        print(f"  {key:15s} {count:6d}  ex: {header_examples[key]!r}")

    print()
    print("=" * 60)
    print("CAMPOS dentro dos comentários (chave=valor) encontrados")
    print("=" * 60)
    for key, count in comment_keys.most_common():
        print(f"  {key:15s} {count:8d}  ex: {comment_examples[key]!r}")

    if depth_stats:
        print()
        print("=" * 60)
        print("Estatística de profundidade ('d=') por arquivo")
        print("=" * 60)
        for file_name, stats in sorted(depth_stats.items(), key=lambda kv: kv[1]["avg"]):
            print(
                f"  avg={stats['avg']:6.1f}  min={stats['min']:3d}  max={stats['max']:3d}  "
                f"n={stats['n']:5d}  {file_name}"
            )
    else:
        print("\nNenhum campo 'd=' encontrado nos comentários amostrados.")


if __name__ == "__main__":
    main()