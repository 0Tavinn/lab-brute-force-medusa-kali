#!/usr/bin/env python3
"""Detecta sinais de força bruta e password spraying em logs de autenticação.

Formatos aceitos:
1. Formato do laboratório (chave=valor), um evento por linha:
   2026-12-30T11:30:01 servico=ftp ip=192.168.56.100 usuario=msfadmin resultado=falha
2. Linhas comuns do sshd:
   Dec 30 11:30:01 host sshd[123]: Failed password for msfadmin from 192.168.56.100 port 22 ssh2

A detecção usa duas regras complementares:
- força bruta clássica: muitas falhas do mesmo IP contra o mesmo usuário;
- password spraying: um IP testando poucos palpites contra muitos usuários,
  justamente para fugir do bloqueio por conta.
"""

from __future__ import annotations

import argparse
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

LAB_RE = re.compile(
    r"servico=(?P<servico>\S+)\s+ip=(?P<ip>\S+)\s+usuario=(?P<usuario>\S+)\s+resultado=(?P<resultado>\S+)"
)
SSHD_RE = re.compile(
    r"Failed password for (?:invalid user )?(?P<usuario>\S+) from (?P<ip>\S+) port"
)


@dataclass(frozen=True)
class Evento:
    servico: str
    ip: str
    usuario: str
    sucesso: bool


def extrair_eventos(texto: str) -> list[Evento]:
    eventos: list[Evento] = []
    for linha in texto.splitlines():
        if match := LAB_RE.search(linha):
            eventos.append(
                Evento(
                    servico=match.group("servico"),
                    ip=match.group("ip"),
                    usuario=match.group("usuario"),
                    sucesso=match.group("resultado").lower() in {"sucesso", "ok", "success"},
                )
            )
        elif match := SSHD_RE.search(linha):
            eventos.append(
                Evento(
                    servico="ssh",
                    ip=match.group("ip"),
                    usuario=match.group("usuario"),
                    sucesso=False,
                )
            )
    return eventos


def analisar(eventos: list[Evento], limite_falhas: int = 5, limite_usuarios: int = 4) -> dict:
    falhas = [e for e in eventos if not e.sucesso]
    sucessos = [e for e in eventos if e.sucesso]

    por_conta = Counter((e.servico, e.ip, e.usuario) for e in falhas)
    forca_bruta = [
        {"servico": s, "ip": ip, "usuario": u, "falhas": n}
        for (s, ip, u), n in sorted(por_conta.items(), key=lambda item: -item[1])
        if n >= limite_falhas
    ]

    usuarios_por_ip: dict[tuple[str, str], set[str]] = defaultdict(set)
    falhas_por_ip = Counter()
    for evento in falhas:
        usuarios_por_ip[(evento.servico, evento.ip)].add(evento.usuario)
        falhas_por_ip[(evento.servico, evento.ip)] += 1
    spraying = [
        {
            "servico": s,
            "ip": ip,
            "usuarios_testados": len(usuarios),
            "falhas": falhas_por_ip[(s, ip)],
        }
        for (s, ip), usuarios in sorted(usuarios_por_ip.items())
        if len(usuarios) >= limite_usuarios
    ]

    # Sucesso depois de uma sequência de falhas é o alerta mais importante:
    # pode indicar que o palpite finalmente acertou.
    sucessos_suspeitos = [
        {"servico": e.servico, "ip": e.ip, "usuario": e.usuario,
         "falhas_anteriores": por_conta[(e.servico, e.ip, e.usuario)]}
        for e in sucessos
        if por_conta[(e.servico, e.ip, e.usuario)] >= 3
    ]

    return {
        "total_eventos": len(eventos),
        "falhas": len(falhas),
        "sucessos": len(sucessos),
        "forca_bruta": forca_bruta,
        "password_spraying": spraying,
        "sucessos_apos_falhas": sucessos_suspeitos,
    }


def gerar_relatorio(resultado: dict) -> str:
    linhas = [
        "# Relatório de análise de logs de autenticação",
        "",
        f"- Eventos analisados: {resultado['total_eventos']}",
        f"- Falhas: {resultado['falhas']}",
        f"- Sucessos: {resultado['sucessos']}",
        "",
        "## Possível força bruta (muitas falhas na mesma conta)",
        "",
    ]
    if resultado["forca_bruta"]:
        linhas += ["| Serviço | IP de origem | Usuário | Falhas |", "|---|---|---|---:|"]
        linhas += [
            f"| {i['servico']} | {i['ip']} | {i['usuario']} | {i['falhas']} |"
            for i in resultado["forca_bruta"]
        ]
    else:
        linhas.append("Nenhum caso acima do limite configurado.")

    linhas += ["", "## Possível password spraying (muitos usuários, mesmo IP)", ""]
    if resultado["password_spraying"]:
        linhas += ["| Serviço | IP de origem | Usuários testados | Falhas |", "|---|---|---:|---:|"]
        linhas += [
            f"| {i['servico']} | {i['ip']} | {i['usuarios_testados']} | {i['falhas']} |"
            for i in resultado["password_spraying"]
        ]
    else:
        linhas.append("Nenhum caso acima do limite configurado.")

    linhas += ["", "## Sucesso após sequência de falhas", ""]
    if resultado["sucessos_apos_falhas"]:
        linhas += [
            f"- {i['servico']}: usuário `{i['usuario']}` entrou a partir de {i['ip']} "
            f"após {i['falhas_anteriores']} falhas. Tratar como incidente até prova em contrário."
            for i in resultado["sucessos_apos_falhas"]
        ]
    else:
        linhas.append("Nenhum sucesso suspeito identificado.")
    linhas.append("")
    return "\n".join(linhas)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path, help="Arquivo de log a analisar.")
    parser.add_argument("--limite-falhas", type=int, default=5)
    parser.add_argument("--limite-usuarios", type=int, default=4)
    parser.add_argument("--saida", type=Path, help="Grava o relatório neste arquivo.")
    args = parser.parse_args()

    eventos = extrair_eventos(args.log.read_text(encoding="utf-8", errors="ignore"))
    relatorio = gerar_relatorio(analisar(eventos, args.limite_falhas, args.limite_usuarios))
    if args.saida:
        args.saida.parent.mkdir(parents=True, exist_ok=True)
        args.saida.write_text(relatorio, encoding="utf-8")
        print(f"Relatório gravado em {args.saida}")
    else:
        print(relatorio)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
