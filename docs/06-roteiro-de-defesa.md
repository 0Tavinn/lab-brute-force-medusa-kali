# 06 — Roteiro de defesa do projeto (entrevista)

Resumo de um minuto: montei um laboratório isolado no VirtualBox, com Kali
Linux auditando um Metasploitable 2 com DVWA em rede host-only, e simulei três
formas de ataque de força bruta com o Medusa — FTP, formulário web e password
spraying em SMB. Depois inverti o olhar: escrevi ferramentas defensivas que
detectam esses ataques nos logs e barram as senhas fracas que o laboratório
explorou.

## Perguntas prováveis e respostas curtas

**Qual a diferença entre força bruta e password spraying?**
Força bruta testa muitas senhas contra uma conta; spraying testa poucas
senhas prováveis contra muitas contas, com pausas, para não disparar o
bloqueio por conta. Por isso a defesa precisa monitorar também o IP de origem.

**Por que wordlist pequena funcionou?**
Porque as senhas eram padrão de fábrica ou previsíveis (`msfadmin`,
`password`). Ataque real começa por credencial padrão e padrões sazonais como
`Empresa@2026`; lista gigante só entra quando a senha é apenas "fraca", não
óbvia. Meu gerador de wordlist demonstra como esses padrões nascem.

**O que o Medusa faz que um script próprio não faria?**
Ele já implementa o protocolo de autenticação de cada serviço (FTP, SMB,
formulário web) com paralelismo e registro de acertos. Eu escrevi scripts em
volta dele com travas de segurança: só aceitam IP da rede do laboratório e só
executam com confirmação explícita; sem isso, apenas exibem o comando.

**Como você detectaria esse ataque em produção?**
Pelos logs de autenticação, com três regras que implementei em Python: muitas
falhas na mesma conta, um IP testando muitos usuários (spraying) e sucesso
após sequência de falhas. O relatório de exemplo está em `evidencias/`.

**Quais mitigações você aplicaria primeiro?**
Trocar credenciais padrão, política de senhas com bloqueio de senhas fracas,
MFA, rate limiting em todo login, desligar serviços legados e enumeração
anônima, e alertar sobre os padrões de log acima.

**Isso é legal/ético?**
Sim, porque o alvo é uma VM minha, deliberadamente vulnerável, em rede
isolada sem saída para a internet. A mesma técnica fora de um ambiente
autorizado seria crime; por isso os scripts recusam qualquer IP fora da rede
do laboratório.

## Limitações honestas do projeto

- O ambiente é didático: Metasploitable 2 e DVWA são antigos e exageradamente
  vulneráveis. Serviços atuais têm proteções que aqui estavam ausentes de
  propósito.
- As wordlists são pequenas e direcionadas ao laboratório; não representam um
  ataque real contra senhas apenas fracas, que usaria listas enormes e muito
  mais tempo.
- O log analisado (`evidencias/auth-lab.log`) é sintético, montado para testar
  o detector com os três padrões; em produção, o formato viria do syslog, do
  Samba e da aplicação web, e o analisador precisaria de parsers para cada um
  (ele já aceita, além do formato do laboratório, linhas comuns do sshd).
- As saídas do Medusa são descritas como resultado esperado a partir das
  credenciais padrão públicas do ambiente; ao reproduzir nas VMs, os arquivos
  `evidencias/medusa-*.log` e prints devem ser gerados da execução real.
