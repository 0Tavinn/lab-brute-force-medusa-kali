"""Testes das ferramentas defensivas do laboratório.

Rodar a partir da raiz do repositório:
    python3 -m unittest discover -s tests -v
"""

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def carregar(nome: str):
    caminho = RAIZ / "scripts" / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(nome, caminho)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


gerar_wordlist = carregar("gerar_wordlist")
analisar_logs = carregar("analisar_logs")
politica = carregar("verificar_politica_senha")


class TestGerarWordlist(unittest.TestCase):
    def test_variacoes_previsiveis(self):
        resultado = gerar_wordlist.gerar_variacoes(["empresa"], [2026], limite=100)
        self.assertIn("empresa", resultado)
        self.assertIn("Empresa@2026", resultado)
        self.assertIn("3mpr3$@", resultado)

    def test_sem_duplicatas_e_com_limite(self):
        resultado = gerar_wordlist.gerar_variacoes(["admin", "admin"], [2025, 2026], limite=10)
        self.assertEqual(len(resultado), 10)
        self.assertEqual(len(resultado), len(set(resultado)))


class TestAnalisarLogs(unittest.TestCase):
    def test_detecta_forca_bruta_spraying_e_sucesso_suspeito(self):
        texto = (RAIZ / "evidencias" / "auth-lab.log").read_text(encoding="utf-8")
        resultado = analisar_logs.analisar(analisar_logs.extrair_eventos(texto))
        self.assertEqual(resultado["total_eventos"], 36)
        self.assertEqual(resultado["falhas"], 33)
        self.assertEqual(resultado["forca_bruta"][0]["usuario"], "msfadmin")
        self.assertEqual(resultado["password_spraying"][0]["usuarios_testados"], 6)
        self.assertEqual(len(resultado["sucessos_apos_falhas"]), 3)

    def test_aceita_linha_do_sshd(self):
        linha = (
            "Dec 30 11:30:01 host sshd[123]: Failed password for msfadmin "
            "from 192.168.56.100 port 22 ssh2"
        )
        eventos = analisar_logs.extrair_eventos(linha)
        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0].servico, "ssh")


class TestPoliticaSenha(unittest.TestCase):
    def test_senha_padrao_do_lab_e_fraca(self):
        resultado = politica.avaliar("msfadmin", usuario="msfadmin")
        self.assertEqual(resultado["classificacao"], "fraca")
        self.assertTrue(any("lista de senhas fracas" in p for p in resultado["problemas"]))

    def test_frase_senha_longa_e_forte(self):
        resultado = politica.avaliar("Cavalo-Bateria-Grampeador-42!", usuario="otavio")
        self.assertEqual(resultado["classificacao"], "forte")
        self.assertEqual(resultado["problemas"], [])


class TestTravasDosScripts(unittest.TestCase):
    def rodar(self, script: str, ip: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["bash", f"scripts/{script}"],
            cwd=RAIZ,
            env={"PATH": "/usr/bin:/bin", "IP_ALVO": ip},
            capture_output=True,
            text=True,
        )

    def test_dry_run_mostra_comando_sem_executar(self):
        resultado = self.rodar("medusa_ftp.sh", "192.168.56.101")
        self.assertEqual(resultado.returncode, 0)
        self.assertIn("-M ftp", resultado.stdout)

    def test_recusa_ip_fora_do_laboratorio(self):
        resultado = self.rodar("medusa_ftp.sh", "8.8.8.8")
        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn("Recusado", resultado.stderr)


if __name__ == "__main__":
    unittest.main()
