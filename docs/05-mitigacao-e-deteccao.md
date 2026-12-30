# 05 — Mitigação e detecção: o outro lado do laboratório

Atacar a própria VM só faz sentido se terminar em defesa. Este documento reúne
o que impediria cada cenário — e o projeto inclui código e exemplos de
configuração para aplicar essas ideias.

## Matriz cenário → mitigação

| Cenário | Causa raiz | Mitigação principal | Mitigações de apoio |
|---|---|---|---|
| FTP | Senha padrão + texto claro + sem limite de tentativas | Aposentar FTP puro (SFTP/FTPS) e trocar a credencial | Desativar anônimo, Fail2Ban, lista de usuários permitidos |
| DVWA (web) | Login sem rate limiting + `admin`/`password` | Rate limiting por IP e conta + MFA para admin | CAPTCHA progressivo, erro genérico, Argon2id/bcrypt |
| SMB spraying | Enumeração anônima + senhas previsíveis | Desligar enumeração anônima + política de senhas | Bloqueio de conta, detecção por IP, SMB2+ obrigatório |

## 1. Política de senhas que barra o laboratório inteiro

Todas as senhas encontradas neste projeto seriam recusadas por uma política
mínima: 12+ caracteres, proibição de senhas padrão/conhecidas, proibição de
senha igual ao usuário e de padrões sazonais. O script
`scripts/verificar_politica_senha.py` implementa essa política:

```bash
python3 scripts/verificar_politica_senha.py --usuario msfadmin
# digite "msfadmin": classificação fraca, com os motivos listados
```

Em produção, some a isso: frase-senha longa e única por serviço, gerenciador
de senhas e MFA — principalmente para contas administrativas e acesso remoto.

## 2. Limitar tentativas (rate limiting e bloqueio)

- **Serviços de rede (FTP/SSH)**: Fail2Ban bloqueando o IP após poucas falhas.
  Exemplo pronto em `config/fail2ban-jail.local.example`
  (5 falhas em 10 minutos → 1 hora de bloqueio).
- **Aplicação web**: limite por IP **e** por conta, com atraso progressivo ou
  CAPTCHA. Só limitar por conta não segura spraying; só por IP não segura
  ataque distribuído.
- **SMB/Windows**: política de bloqueio de conta (limite + janela + duração)
  combinada com monitoramento, porque o spraying foi desenhado para ficar
  abaixo do limite por conta.

## 3. Reduzir a superfície

- Desligar serviços que não são usados e versões antigas de protocolo
  (SMBv1, FTP puro, Telnet).
- Desativar enumeração anônima (`restrict anonymous = 2` no Samba) e acesso
  anônimo em compartilhamentos e FTP.
- Trocar **toda** credencial de fábrica na instalação — incluindo aplicação
  web, banco de dados e interface de gerenciamento.
- Resumo de hardening por serviço em `config/hardening-servicos.example.conf`.

## 4. Detectar: ler os logs como um defensor

O laboratório gera um padrão muito reconhecível nos logs: muitas falhas do
mesmo IP, e um sucesso logo depois. O script `scripts/analisar_logs.py`
automatiza essa leitura com três regras:

1. **Força bruta clássica**: 5+ falhas do mesmo IP contra a mesma conta.
2. **Password spraying**: um IP testando 4+ usuários no mesmo serviço.
3. **Sucesso após falhas**: login aceito depois de 3+ falhas da mesma origem —
   o alerta mais importante, porque pode significar que o palpite acertou.

Demonstração com o log sintético do projeto (36 eventos resumindo os três
cenários):

```bash
python3 scripts/analisar_logs.py evidencias/auth-lab.log
```

O relatório gerado está em `evidencias/relatorio-analise-logs.md`: ele aponta
a força bruta no FTP (6 falhas em `msfadmin`), o spraying no SMB (6 usuários
testados pelo mesmo IP) e os três sucessos após sequências de falhas. Em um
ambiente real, essas regras viram alertas no SIEM, com resposta definida:
bloquear o IP, forçar troca de senha da conta atingida e revisar o que foi
acessado após o login suspeito.

## 5. Checklist de defesa (resumo para entrevista)

1. Credencial padrão trocada e inventário de contas revisado.
2. Senhas longas, únicas, com bloqueio de senhas fracas/vazadas e MFA.
3. Rate limiting e bloqueio progressivo em todo ponto de login.
4. Serviços legados desligados; enumeração anônima desativada.
5. Logs de autenticação centralizados, com alerta para força bruta, spraying
   e sucesso após falhas.
6. Teste periódico autorizado (como este laboratório) para confirmar que as
   defesas funcionam — e não só existem no papel.
