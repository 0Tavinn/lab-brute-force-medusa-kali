# 03 — Cenário 2: automação de tentativas no formulário web (DVWA)

## A vulnerabilidade

O DVWA (Damn Vulnerable Web Application) é uma aplicação web feita para ser
atacada em laboratório. No nível de segurança baixo, o formulário de login não
tem limite de tentativas, não tem CAPTCHA e responde de forma previsível:
`Login failed` quando erra. Para uma ferramenta de automação, isso é um
convite: basta repetir o POST trocando a senha até a resposta mudar. A conta
administrativa padrão, pública e documentada, é `admin` / `password`.

## Mapeando o formulário antes de automatizar

Antes de qualquer automação, o passo profissional é entender o formulário:
quais campos ele envia e qual é a resposta de erro. Com `curl`, um único teste
manual mostra os dois:

```bash
curl -s -X POST "http://$IP_ALVO/dvwa/login.php" \
  -d "username=admin&password=errada&Login=Login" | grep -i "login failed"
```

Campos identificados: `username`, `password` e o botão `Login=Login`.
Sinal de falha: o texto `Login failed` na página de resposta.

## Comando do Medusa

O módulo `web-form` recebe três parâmetros: o caminho do formulário, o texto
que indica falha e o corpo do POST. No `FORM-DATA`, o Medusa injeta o usuário
no primeiro campo vazio e a senha no segundo:

```bash
medusa -h 192.168.56.101 -u admin -P wordlists/passwords-lab.txt \
  -M web-form \
  -m 'FORM:/dvwa/login.php' \
  -m 'DENY-SIGNAL:Login failed' \
  -m 'FORM-DATA:post?username=&password=&Login=Login' \
  -t 4 -f -O evidencias/medusa-dvwa.log
```

Ou, com a trava de segurança do projeto:

```bash
./scripts/medusa_dvwa.sh
CONFIRMO_LAB=sim ./scripts/medusa_dvwa.sh --executar
```

## Resultado esperado e validação

Quando a senha `password` é testada, a resposta não contém mais
`Login failed`, e o Medusa registra `ACCOUNT FOUND` com `admin / password`.
Validação manual: abrir `http://192.168.56.101/dvwa/` no navegador do Kali e
entrar com a credencial encontrada.

## Armadilhas reais deste cenário

Este cenário ensina também onde a automação tropeça — pontos que valem em
qualquer auditoria web:

1. **Token anti-CSRF**: versões atuais do DVWA incluem um campo oculto
   `user_token` que muda a cada requisição. O módulo `web-form` do Medusa não
   renova esse token, então as tentativas podem falhar mesmo com a senha
   certa. Na cópia antiga do DVWA que acompanha o Metasploitable 2, esse
   obstáculo não existe; se você instalar um DVWA atual, esse é o primeiro
   suspeito quando "nada funciona".
2. **Redirecionamento (HTTP 302)**: login bem-sucedido costuma redirecionar.
   Se a ferramenta interpretar o 302 como erro, o acerto passa despercebido.
   Por isso a validação manual no navegador faz parte do processo.
3. **Sinal de falha errado**: se o `DENY-SIGNAL` não corresponder ao texto
   real da página, toda tentativa parece sucesso (ou nenhuma). O teste com
   `curl` antes da automação evita esse falso positivo clássico.

## O que isso ensina

- Formulário de login sem rate limiting é uma API de adivinhação de senhas.
- Mensagens de erro previsíveis ajudam o atacante a automatizar; em produção,
  a mensagem deve ser genérica e o comportamento, uniforme.
- Credencial padrão de aplicação (`admin`/`password`) precisa ser trocada na
  instalação, mesmo em ferramenta interna.

Mitigações em [05-mitigacao-e-deteccao.md](05-mitigacao-e-deteccao.md): rate
limiting por IP e por conta, bloqueio progressivo/CAPTCHA, MFA para
administradores e senhas armazenadas com Argon2id ou bcrypt.
