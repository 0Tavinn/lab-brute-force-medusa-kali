# 02 — Cenário 1: força bruta em FTP

## A vulnerabilidade

O FTP clássico autentica com usuário e senha **em texto claro** e, na
configuração padrão de muitos servidores antigos, não limita tentativas. Isso
combina dois problemas: quem observa a rede lê a senha, e quem ataca pode
testar palpites sem pressa. No Metasploitable 2, o vsftpd aceita o usuário de
sistema `msfadmin`, cuja senha padrão documentada é igual ao nome da conta —
o palpite mais óbvio possível.

## Reconhecimento

```bash
nmap -sV -p 21 "$IP_ALVO"
# 21/tcp open  ftp  vsftpd 2.3.4
```

Também vale testar o acesso anônimo, outro erro clássico de configuração:

```bash
ftp "$IP_ALVO"   # usuário: anonymous, senha: qualquer e-mail
```

## Wordlist

Em vez de uma lista gigante, o laboratório usa uma lista curta e direcionada
(`wordlists/passwords-lab.txt`, 14 candidatas): senhas mais comuns, padrões de
empresa/ano e as credenciais padrão públicas do próprio ambiente de estudo.
A lição é o tamanho: com senha padrão, nem é preciso uma lista grande.

Para gerar variações a partir de palavras conhecidas (nome da empresa fictícia,
cidade, ano), o projeto traz um gerador próprio:

```bash
python3 scripts/gerar_wordlist.py --palavras empresa recife --anos 2025 2026 \
  --saida wordlists/gerada-lab.txt
```

Ele produz variações previsíveis como `Empresa@2026` e `3mpr3$@` — exatamente
o tipo de "senha esperta" que muita gente escolhe e que um atacante testa nos
primeiros minutos.

## Comando do Medusa

```bash
medusa -h 192.168.56.101 -u msfadmin -P wordlists/passwords-lab.txt \
  -M ftp -t 4 -f -O evidencias/medusa-ftp.log
```

Ou, com a trava de segurança do projeto:

```bash
./scripts/medusa_ftp.sh                                  # só exibe o comando
CONFIRMO_LAB=sim ./scripts/medusa_ftp.sh --executar      # executa na VM
```

| Opção | Significado |
|---|---|
| `-h` | Host alvo |
| `-u` | Usuário único conhecido |
| `-P` | Arquivo de senhas candidatas |
| `-M ftp` | Módulo do protocolo FTP |
| `-t 4` | 4 tentativas em paralelo |
| `-f` | Para no primeiro acerto |
| `-O` | Grava as credenciais encontradas em arquivo de evidência |

## Resultado esperado e validação

A saída do Medusa marca o acerto com `ACCOUNT FOUND` e a combinação
`msfadmin / msfadmin`, que também fica registrada em
`evidencias/medusa-ftp.log`. A validação é entrar de verdade e listar o
conteúdo, provando que a credencial funciona (e não é um falso positivo):

```bash
ftp 192.168.56.101
# usuário msfadmin, senha encontrada
ftp> ls
ftp> bye
```

## O que isso ensina

- Senha igual ao usuário, ou padrão de fábrica, cai em segundos com uma
  wordlist de 14 itens. O problema não é a ferramenta: é a credencial.
- Sem limite de tentativas e sem atraso entre falhas, o servidor colabora com
  o atacante.
- FTP puro não deveria existir em produção: a conversa inteira, senha
  incluída, viaja legível na rede.

Mitigações detalhadas em [05-mitigacao-e-deteccao.md](05-mitigacao-e-deteccao.md):
aposentar o FTP em favor de SFTP/FTPS, desativar acesso anônimo, limitar
falhas com Fail2Ban e trocar qualquer credencial padrão.
