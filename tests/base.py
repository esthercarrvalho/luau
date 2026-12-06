"""Apoio aos testes: cada teste usa um banco SQLite temporário e limpo."""

import tempfile
import unittest
from pathlib import Path

from app import create_app
from app.exemplo import popular
from app.repositories.conexao import inicializar_banco
from app.servicos import criar_servicos
from config import TesteConfig


class BaseBanco(unittest.TestCase):
    """Banco temporário + services, sem Flask (camadas de baixo)."""

    def setUp(self):
        self._pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self._pasta.cleanup)
        self.caminho = str(Path(self._pasta.name) / "teste.db")
        inicializar_banco(self.caminho)
        self.servicos = criar_servicos(self.caminho)


class BaseWeb(unittest.TestCase):
    """Aplicação Flask completa, com banco temporário e dados de exemplo."""

    com_exemplo = True

    def setUp(self):
        self._pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self._pasta.cleanup)
        self.caminho = str(Path(self._pasta.name) / "teste.db")
        self.app = create_app(TesteConfig, database=self.caminho)
        self.servicos = self.app.extensions["luau"]
        if self.com_exemplo:
            popular(self.servicos)
        self.cliente = self.app.test_client()

    def atividade(self, nome):
        return next(a for a in self.servicos.atividades.listar() if a.nome == nome)

    def convidado(self, nome):
        return next(c for c in self.servicos.pessoas.listar_convidados()
                    if c.nome == nome)

    def item(self, nome):
        return next(i for i in self.servicos.itens.listar() if i.nome == nome)

    def texto(self, resposta):
        return resposta.get_data(as_text=True)
