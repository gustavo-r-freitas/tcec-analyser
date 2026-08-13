#!/usr/bin/env python3
"""
inspect_gamelist.py

Mostra a estrutura real de gamelist.json: quais chaves cada evento tem,
com que frequência, e um exemplo de cada. Também permite buscar a entrada
de um evento específico pelo nome, sem supor nomes de campo — só reportando
o que existe de fato no arquivo.

Uso:
    python inspect_gamelist.py
    python inspect_gamelist.py --grep 4k_Testing   # ver a entrada de um evento específico
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspeciona a estrutura de gamelist.json")
    parser.add_argument(
        "--gamelist",
        type=Path,
        default=ROOT / "data" / "raw" / "tcecgames" / "gamelist.json",
    )
    parser.add_argument(
        "--grep",
        type=str,
        default=None,
        help="Mostra a(s) entrada(s) cujo texto (qualquer campo) contenha essa substring",
    )
    args = parser.parse_args()

    with args.gamelist.open("r", encoding="utf-8") as f:
        data = json.load(f)

    # gamelist.json pode ser uma lista ou um dict de listas; lida com os dois casos.
    if isinstance(data, dict):
        entries = []
        for value in data.values():
            if isinstance(value, list):
                entries.extend(value)
        if not entries:
            entries = [data]
    else:
        entries = data

    print(f"Tipo do JSON raiz: {type(data).__name__}")
    print(f"Total de entradas de evento encontradas: {len(entries)}\n")

    key_counter: Counter = Counter()
    key_examples: dict = {}
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        for key, value in entry.items():
            key_counter[key] += 1
            key_examples.setdefault(key, value)

    print("=" * 60)
    print("CHAVES encontradas em gamelist.json (chave: em quantos eventos | exemplo)")
    print("=" * 60)
    for key, count in key_counter.most_common():
        print(f"  {key:15s} {count:6d}  ex: {key_examples[key]!r}")

    if args.grep:
        print()
        print("=" * 60)
        print(f"Entradas contendo '{args.grep}'")
        print("=" * 60)
        needle = args.grep.lower()
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            if any(needle in str(v).lower() for v in entry.values()):
                print(json.dumps(entry, ensure_ascii=False, indent=2))
                print("-" * 40)


if __name__ == "__main__":
    main()