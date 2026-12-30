#!/usr/bin/env bash
# Travas de segurança compartilhadas pelos scripts do laboratório.
# Objetivo: impedir que um comando de estudo seja disparado, por engano,
# contra um endereço fora da rede isolada das máquinas virtuais.

# Só aceita a rede host-only padrão do VirtualBox usada neste projeto
# (192.168.56.0/24). Qualquer outro destino é recusado.
validar_ip_do_lab() {
  local ip="$1"
  if [[ ! "$ip" =~ ^192\.168\.56\.([0-9]{1,3})$ ]]; then
    echo "Recusado: '$ip' não está na rede do laboratório (192.168.56.0/24)." >&2
    echo "Confira o IP da VM alvo com 'ip a' dentro dela e tente de novo." >&2
    return 1
  fi
  local ultimo_octeto="${BASH_REMATCH[1]}"
  if (( ultimo_octeto < 2 || ultimo_octeto > 254 )); then
    echo "Recusado: '$ip' não é um endereço de VM válido nesta rede." >&2
    return 1
  fi
}

# Sem a confirmação explícita, os scripts apenas mostram o comando (dry-run).
exigir_confirmacao() {
  if [[ "${CONFIRMO_LAB:-}" != "sim" ]]; then
    echo "Modo de exibição: nenhum ataque foi executado."
    echo "Para rodar contra a sua VM de laboratório, use:"
    echo "  CONFIRMO_LAB=sim $0 --executar"
    return 1
  fi
}

quer_executar() {
  [[ "${1:-}" == "--executar" ]]
}
