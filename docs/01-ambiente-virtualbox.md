# 01 — Ambiente do laboratório

## Objetivo

Montar um laboratório fechado, reproduzível e seguro para estudar ataques de
força bruta sem tocar em nenhum sistema real. Duas máquinas virtuais conversam
apenas entre si, em uma rede interna do VirtualBox.

| Máquina | Papel | IP sugerido | Ferramentas / serviços |
|---|---|---|---|
| Kali Linux | Auditoria (atacante controlado) | 192.168.56.100 | Medusa, Nmap, enum4linux, scripts deste repositório |
| Metasploitable 2 | Alvo vulnerável intencional | 192.168.56.101 | FTP (21), HTTP com DVWA (80), SMB/Samba (139/445) |

![Arquitetura do laboratório](../images/arquitetura-lab.svg)

## Regras de segurança do laboratório

1. As duas VMs usam **somente** o adaptador **Host-Only** (rede
   `192.168.56.0/24`). Nada de adaptador em modo bridge na rede de casa ou da
   empresa, e nada de redirecionamento de portas no roteador.
2. O Metasploitable 2 é uma máquina deliberadamente vulnerável: ele **nunca**
   deve ficar exposto à internet, nem por poucos minutos.
3. Faça um **snapshot** das duas VMs antes dos testes. Se algo travar ou uma
   conta bloquear, você volta ao estado limpo em segundos.
4. Todos os comandos deste projeto pressupõem autorização sobre o alvo — aqui,
   a autorização existe porque o alvo é a sua própria VM de estudo.

## Passo a passo

### 1. Criar a rede host-only

No VirtualBox: **Arquivo → Ferramentas → Gerenciador de Rede → Criar**.
A rede padrão costuma ser `192.168.56.0/24`, com o hospedeiro em
`192.168.56.1`. O DHCP pode ficar ligado; se preferir IPs fixos, desligue o
DHCP e configure os endereços manualmente dentro de cada VM.

### 2. Importar as VMs

- **Kali Linux**: imagem oficial em <https://www.kali.org/get-kali/> (versão
  para VirtualBox). Recomendado: 2 CPUs, 4 GB de RAM, 25 GB de disco.
- **Metasploitable 2**: imagem da Rapid7 para estudo de pentest. Recomendado:
  1 CPU, 1 GB de RAM. O login de console padrão, público e documentado, é
  `msfadmin` / `msfadmin` — é justamente esse tipo de credencial padrão que o
  laboratório explora.

Nas duas VMs: **Configurações → Rede → Adaptador 1 → Host-Only**, selecionando
a rede criada no passo 1. Desative outros adaptadores.

### 3. Conferir os endereços

Dentro de cada VM:

```bash
ip a
```

Anote o IP do Metasploitable. Neste projeto ele aparece como
`192.168.56.101`; se o seu for outro, exporte a variável antes de usar os
scripts (a trava de segurança só aceita endereços `192.168.56.x`):

```bash
export IP_ALVO=192.168.56.101
```

Do Kali, confirme que o alvo responde e veja os serviços abertos:

```bash
ping -c 3 "$IP_ALVO"
nmap -sV -p 21,80,139,445 "$IP_ALVO"
```

Saída esperada (resumida): `21/tcp open ftp vsftpd`, `80/tcp open http Apache`
e `139/445/tcp open netbios-ssn/microsoft-ds Samba`. É o mapa dos três
cenários: FTP, DVWA e SMB.

### 4. Instalar/conferir o Medusa no Kali

O Kali já traz o Medusa. Para confirmar e ver os módulos disponíveis:

```bash
medusa -V
medusa -d | grep -E 'ftp|web-form|smbnt'
medusa -M web-form -q   # ajuda específica do módulo de formulário web
```

### 5. Clonar este repositório no Kali

```bash
git clone https://github.com/0Tavinn/lab-brute-force-medusa-kali.git
cd lab-brute-force-medusa-kali
chmod +x scripts/*.sh scripts/*.py
```

Os scripts de ataque rodam em **modo de exibição** por padrão: eles mostram o
comando exato do Medusa, mas não executam nada. Para executar de verdade
contra a sua VM, é preciso confirmar explicitamente:

```bash
CONFIRMO_LAB=sim ./scripts/medusa_ftp.sh --executar
```

Essa trava, somada à validação do IP, existe para que nenhum comando de estudo
seja disparado contra o endereço errado por engano.
