#!/usr/bin/env python3
"""Gera uma wordlist pequena e direcionada para o laboratório.

A ideia não é criar uma lista gigante, e sim demonstrar como senhas fracas
costumam nascer de padrões previsíveis: palavra conhecida, ano, sufixos
numéricos e substituições simples (leet). Use apenas no ambiente de estudo.
"""

from __future__ import annotations

import argparse
from pathlib import Path

LEET = str.maketrans({"a": "@", "e": "3", "i": "1", "o": "0", "s": "$"})


def gerar_variacoes(palavras: list[str], anos: list[int], limite: int = 500) -> list[str]:
    """Retorna variações únicas, preservando a ordem de geração."""
    resultado: list[str] = []
    vistos: set[str] = set()

    def adicionar(candidata: str) -> None:
        if candidata and candidata not in vistos and len(resultado) < limite:
            vistos.add(candidata)
            resultado.append(candidata)

    for palavra_bruta in palavras:
        palavra = palavra_bruta.strip()
        if not palavra:
            continue
        bases = [palavra, palavra.lower(), palavra.capitalize(), palavra.upper()]
        for base in bases:
            adicionar(base)
            adicionar(base.translate(LEET))
            for sufixo in ("123", "1234", "!", "@123"):
                adicionar(f"{base}{sufixo}")
            for ano in anos:
                adicionar(f"{base}{ano}")
                adicionar(f"{base}@{ano}")
                adicionar(f"{base}{ano}!")
    return resultado


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--palavras",
        nargs="+",
        default=["msfadmin", "admin", "empresa", "recife"],
        help="Palavras-base do laboratório (ex.: nome do serviço ou da empresa fictícia).",
    )
    parser.add_argument("--anos", nargs="+", type=int, default=[2025, 2026])
    parser.add_argument("--limite", type=int, default=500)
    parser.add_argument("--saida", type=Path, help="Arquivo de saída. Sem ele, imprime na tela.")
    args = parser.parse_args()

    variacoes = gerar_variacoes(args.palavras, args.anos, args.limite)
    texto = "\n".join(variacoes) + "\n"
    if args.saida:
        args.saida.parent.mkdir(parents=True, exist_ok=True)
        args.saida.write_text(texto, encoding="utf-8")
        print(f"{len(variacoes)} senhas candidatas gravadas em {args.saida}")
    else:
        print(texto, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
