#!/usr/bin/env python3
"""Avalia uma senha contra uma política mínima e uma lista de senhas fracas.

É o outro lado do laboratório: depois de ver o Medusa acertar senhas padrão,
este script mostra como uma política simples barraria essas escolhas no
cadastro. A senha nunca é gravada em arquivo nem enviada para a rede.
"""

from __future__ import annotations

import argparse
import getpass
import math
import re
from pathlib import Path

SENHAS_FRACAS = {
    "123456", "123456789", "password", "admin", "letmein", "qwerty",
    "msfadmin", "user", "postgres", "service", "batman", "senha123",
}


def entropia_estimada(senha: str) -> float:
    """Estimativa grosseira de entropia, útil só para comparar escolhas."""
    pool = 0
    if re.search(r"[a-z]", senha):
        pool += 26
    if re.search(r"[A-Z]", senha):
        pool += 26
    if re.search(r"\d", senha):
        pool += 10
    if re.search(r"[^A-Za-z0-9]", senha):
        pool += 32
    if pool == 0:
        return 0.0
    return len(senha) * math.log2(pool)


def avaliar(senha: str, usuario: str = "") -> dict:
    problemas: list[str] = []
    if len(senha) < 12:
        problemas.append("tem menos de 12 caracteres")
    if not re.search(r"[a-z]", senha):
        problemas.append("não tem letra minúscula")
    if not re.search(r"[A-Z]", senha):
        problemas.append("não tem letra maiúscula")
    if not re.search(r"\d", senha):
        problemas.append("não tem número")
    if not re.search(r"[^A-Za-z0-9]", senha):
        problemas.append("não tem símbolo")
    if senha.lower() in SENHAS_FRACAS:
        problemas.append("está na lista de senhas fracas/padrão do laboratório")
    if usuario and usuario.lower() in senha.lower():
        problemas.append("contém o nome de usuário")
    if re.search(r"(.)\1\1", senha):
        problemas.append("repete o mesmo caractere três ou mais vezes")
    if re.search(r"1234|abcd|qwerty", senha.lower()):
        problemas.append("contém sequência previsível de teclado")

    entropia = entropia_estimada(senha)
    if problemas or entropia < 50:
        classificacao = "fraca"
    elif entropia < 80:
        classificacao = "média"
    else:
        classificacao = "forte"
    return {"classificacao": classificacao, "entropia_bits": round(entropia, 1),
            "problemas": problemas}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usuario", default="", help="Usuário dono da senha (opcional).")
    parser.add_argument(
        "--arquivo-fracas",
        type=Path,
        help="Wordlist extra de senhas proibidas, uma por linha.",
    )
    args = parser.parse_args()

    if args.arquivo_fracas and args.arquivo_fracas.exists():
        SENHAS_FRACAS.update(
            linha.strip().lower()
            for linha in args.arquivo_fracas.read_text(encoding="utf-8").splitlines()
            if linha.strip()
        )

    senha = getpass.getpass("Digite a senha para avaliar (não será exibida): ")
    resultado = avaliar(senha, args.usuario)
    print(f"Classificação: {resultado['classificacao']}")
    print(f"Entropia estimada: {resultado['entropia_bits']} bits")
    if resultado["problemas"]:
        print("Problemas encontrados:")
        for problema in resultado["problemas"]:
            print(f"- {problema}")
    else:
        print("Nenhum problema da política mínima foi encontrado.")
    print("Recomendação: frase-senha longa e única, gerenciador de senhas e MFA.")
    return 1 if resultado["classificacao"] == "fraca" else 0


if __name__ == "__main__":
    raise SystemExit(main())
