# Laboratório de força bruta com Kali Linux e Medusa

Projeto prático de cibersegurança: simulação controlada de ataques de força
bruta contra um ambiente deliberadamente vulnerável (Metasploitable 2 + DVWA),
com documentação completa dos três cenários — FTP, formulário web e password
spraying em SMB — e, como diferencial, as ferramentas defensivas para detectar
e prevenir exatamente esses ataques.

![Arquitetura do laboratório](images/arquitetura-lab.svg)

> **Uso autorizado apenas.** Todo o conteúdo pressupõe um laboratório próprio
> e isolado (VMs no VirtualBox, rede host-only, sem saída para a internet).
> Testar credenciais em sistemas de terceiros sem autorização é crime. Os
> scripts deste repositório reforçam isso na prática: eles recusam qualquer IP
> fora da rede do laboratório (`192.168.56.0/24`) e, sem confirmação
> explícita, apenas exibem o comando em vez de executá-lo.

## O que foi feito

| Cenário | Alvo | Técnica | Resultado no laboratório |
|---|---|---|---|
| 1. FTP | vsftpd do Metasploitable 2 (porta 21) | Força bruta com wordlist direcionada | `msfadmin` encontrado após 6 falhas — senha padrão igual ao usuário |
| 2. Web | Formulário de login do DVWA (porta 80) | Automação de POST com o módulo `web-form` | `admin` encontrado após 4 falhas — senha padrão `password` |
| 3. SMB | Samba do Metasploitable 2 (139/445) | Enumeração de usuários + password spraying | 4 senhas testadas contra 6 usuários; acerto na conta com senha igual ao nome |

A lição central: nenhuma senha caiu para uma lista gigante. Todas caíram para
credencial padrão ou padrão previsível, com wordlists de 4 a 14 itens. O
problema que o laboratório expõe não é a força da ferramenta — é a fraqueza
das credenciais e a ausência de limite de tentativas.

## Como reproduzir

1. Monte as duas VMs em rede host-only seguindo
   [docs/01-ambiente-virtualbox.md](docs/01-ambiente-virtualbox.md)
   (Kali em `192.168.56.100`, Metasploitable 2 em `192.168.56.101`).
2. Clone este repositório no Kali e confira os comandos sem executar nada:

   ```bash
   ./scripts/medusa_ftp.sh
   ./scripts/medusa_dvwa.sh
   ./scripts/medusa_smb_spraying.sh
   ```

3. Execute cada cenário contra a sua VM, com a confirmação explícita:

   ```bash
   CONFIRMO_LAB=sim ./scripts/medusa_ftp.sh --executar
   CONFIRMO_LAB=sim ./scripts/medusa_dvwa.sh --executar
   CONFIRMO_LAB=sim ./scripts/medusa_smb_spraying.sh --executar
   ```

4. Valide cada credencial encontrada com login manual e compare com a
   documentação de cada cenário em `docs/02`, `docs/03` e `docs/04`.

Os comandos equivalentes do Medusa, explicados opção por opção, estão nos
documentos de cada cenário. Exemplo do cenário FTP:

```bash
medusa -h 192.168.56.101 -u msfadmin -P wordlists/passwords-lab.txt \
  -M ftp -t 4 -f -O evidencias/medusa-ftp.log
```

## O outro lado: detecção e prevenção

Atacar a própria VM só vale se terminar em defesa. Por isso o repositório traz
três ferramentas em Python, testadas e sem dependências externas:

- **`scripts/analisar_logs.py`** — detecta em logs de autenticação os três
  padrões do laboratório: força bruta clássica (muitas falhas na mesma
  conta), password spraying (um IP testando muitos usuários) e sucesso após
  sequência de falhas. Demonstração:

  ```bash
  python3 scripts/analisar_logs.py evidencias/auth-lab.log
  ```

  Sobre o log sintético de 36 eventos que resume os três cenários, ele aponta
  a força bruta no FTP, o spraying no SMB (6 usuários, mesmo IP) e os três
  sucessos suspeitos. Relatório completo em
  [evidencias/relatorio-analise-logs.md](evidencias/relatorio-analise-logs.md).

- **`scripts/verificar_politica_senha.py`** — avalia uma senha contra uma
  política mínima (12+ caracteres, classes de caracteres, bloqueio de senhas
  padrão e de senha igual ao usuário). Todas as senhas encontradas no
  laboratório seriam recusadas por ela.

- **`scripts/gerar_wordlist.py`** — gera variações previsíveis a partir de
  palavras conhecidas (`Empresa@2026`, `3mpr3$@`), mostrando por que "senha
  esperta" com nome da empresa e ano é um dos primeiros palpites de um
  atacante — e deve ser barrada no cadastro.

Exemplos de configuração de mitigação (Fail2Ban, hardening de FTP/SMB/web)
estão em `config/`, e a matriz cenário → mitigação, em
[docs/05-mitigacao-e-deteccao.md](docs/05-mitigacao-e-deteccao.md).

## Estrutura do repositório

```text
.
├── README.md
├── docs/
│   ├── 01-ambiente-virtualbox.md        # montagem das VMs e da rede isolada
│   ├── 02-cenario-ftp.md                # força bruta em FTP
│   ├── 03-cenario-dvwa.md               # automação no formulário web
│   ├── 04-cenario-smb-password-spraying.md
│   ├── 05-mitigacao-e-deteccao.md       # defesas e leitura de logs
│   └── 06-roteiro-de-defesa.md          # resumo e perguntas de entrevista
├── scripts/
│   ├── lib_lab.sh                       # travas de segurança (IP e confirmação)
│   ├── medusa_ftp.sh
│   ├── medusa_dvwa.sh
│   ├── medusa_smb_spraying.sh
│   ├── gerar_wordlist.py
│   ├── analisar_logs.py
│   └── verificar_politica_senha.py
├── wordlists/
│   ├── users-lab.txt                    # usuários enumerados no laboratório
│   ├── passwords-lab.txt                # 14 senhas candidatas direcionadas
│   └── spraying-lab.txt                 # 4 senhas prováveis do spraying
├── config/
│   ├── fail2ban-jail.local.example
│   └── hardening-servicos.example.conf
├── evidencias/
│   ├── auth-lab.log                     # log sintético dos três cenários
│   └── relatorio-analise-logs.md        # saída do detector sobre esse log
├── images/
│   └── arquitetura-lab.svg
└── tests/
    └── test_ferramentas.py              # 8 testes das ferramentas e das travas
```

## Testes

```bash
python3 -m unittest discover -s tests -v
# Ran 8 tests ... OK
```

Os testes cobrem a geração de wordlist, a detecção dos três padrões no log, a
política de senhas e as travas de segurança dos scripts (dry-run por padrão e
recusa de IP fora do laboratório).

## O que aprendi

- Força bruta moderna raramente é "milhões de palpites": é credencial padrão,
  senha igual ao usuário e padrão sazonal, testados com calma.
- Bloqueio por conta não enxerga password spraying; a detecção precisa olhar
  o comportamento da origem, não só o destino.
- Automatizar formulário web exige mapear o formulário antes (campos, sinal de
  erro, token anti-CSRF, redirecionamento) — e validar o acerto manualmente,
  porque falso positivo é comum.
- Defesa eficaz é em camadas: política de senhas, MFA, rate limiting, serviços
  legados desligados, enumeração anônima desativada e logs com alerta.

## Limitações

Ambiente didático e antigo de propósito (Metasploitable 2/DVWA), wordlists
pequenas e direcionadas, e log de demonstração sintético. As saídas do Medusa
são descritas como resultado esperado a partir das credenciais padrão públicas
do ambiente; ao reproduzir nas VMs, os arquivos `evidencias/medusa-*.log` e
capturas de tela devem vir da execução real. Detalhes em
[docs/06-roteiro-de-defesa.md](docs/06-roteiro-de-defesa.md).

## Referências

- Kali Linux — <https://www.kali.org/>
- Medusa (Foofus Networking Services) — <https://jmk-foofus.github.io/medusa/>
- DVWA — <https://github.com/digininja/DVWA>
- Metasploitable 2 Exploitability Guide (Rapid7) —
  <https://docs.rapid7.com/metasploit/metasploitable-2-exploitability-guide/>
- Nmap — <https://nmap.org/>

## Autor

Luiz Otávio de Souza Azevedo — projeto do desafio prático de cibersegurança da
DIO (Kali Linux + Medusa). GitHub: <https://github.com/0Tavinn> ·
LinkedIn: <https://www.linkedin.com/in/luiz-otavio-azevedo/>
