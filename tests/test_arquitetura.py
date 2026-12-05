"""Regras de arquitetura: só os repositories falam SQL; nada de except genérico."""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1] / "app"
SQL = re.compile(r"\b(SELECT\s.+\sFROM|INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|CREATE\s+TABLE)\b",
                 re.IGNORECASE)


def arquivos(*pastas):
    for pasta in pastas:
        yield from sorted((RAIZ / pasta).rglob("*.py"))


class TestArquitetura(unittest.TestCase):
    def test_services_rotas_e_models_nao_usam_banco_nem_sql(self):
        for arquivo in arquivos("services", "routes", "models"):
            texto = arquivo.read_text(encoding="utf-8")
            with self.subTest(arquivo=arquivo.name):
                self.assertNotIn("sqlite3", texto)
                self.assertNotIn("repositories.conexao", texto)
                self.assertIsNone(SQL.search(texto), "SQL fora do repository")

    def test_models_e_services_nao_conhecem_o_flask(self):
        for arquivo in arquivos("services", "models", "repositories"):
            with self.subTest(arquivo=arquivo.name):
                importa_flask = re.search(r"^\s*(from|import)\s+flask", arquivo.read_text(encoding="utf-8"),
                                          re.MULTILINE)
                self.assertIsNone(importa_flask)

    def test_rotas_nao_importam_repositories_nem_models(self):
        for arquivo in arquivos("routes"):
            texto = arquivo.read_text(encoding="utf-8")
            with self.subTest(arquivo=arquivo.name):
                self.assertNotIn("app.repositories", texto)
                self.assertNotIn("app.models", texto)

    def test_nenhum_except_generico(self):
        proibido = re.compile(r"except\s*:|except\s+(Exception|BaseException)\b")
        for arquivo in sorted(RAIZ.rglob("*.py")):
            with self.subTest(arquivo=str(arquivo.relative_to(RAIZ))):
                self.assertIsNone(proibido.search(arquivo.read_text(encoding="utf-8")))

    def test_nao_ha_segredos_no_codigo(self):
        raiz = RAIZ.parent
        for arquivo in (raiz / "config.py", raiz / "run.py"):
            atribuicao = re.search(r"^\s*\w*(password|senha|token)\w*\s*=\s*[\"'][^\"']+[\"']",
                                   arquivo.read_text(encoding="utf-8"),
                                   re.IGNORECASE | re.MULTILINE)
            self.assertIsNone(atribuicao, "segredo escrito direto no código")


if __name__ == "__main__":
    unittest.main()
