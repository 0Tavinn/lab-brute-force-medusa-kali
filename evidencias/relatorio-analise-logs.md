# Relatório de análise de logs de autenticação

- Eventos analisados: 36
- Falhas: 33
- Sucessos: 3

## Possível força bruta (muitas falhas na mesma conta)

| Serviço | IP de origem | Usuário | Falhas |
|---|---|---|---:|
| ftp | 192.168.56.100 | msfadmin | 6 |

## Possível password spraying (muitos usuários, mesmo IP)

| Serviço | IP de origem | Usuários testados | Falhas |
|---|---|---:|---:|
| smb | 192.168.56.100 | 6 | 23 |

## Sucesso após sequência de falhas

- ftp: usuário `msfadmin` entrou a partir de 192.168.56.100 após 6 falhas. Tratar como incidente até prova em contrário.
- dvwa: usuário `admin` entrou a partir de 192.168.56.100 após 4 falhas. Tratar como incidente até prova em contrário.
- smb: usuário `msfadmin` entrou a partir de 192.168.56.100 após 3 falhas. Tratar como incidente até prova em contrário.
