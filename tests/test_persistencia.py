"""Os dados continuam salvos depois de encerrar e reiniciar a aplicação."""

import tempfile
import unittest
from pathlib import Path

from app import create_app
from app.exemplo import popular
from config import TesteConfig


class TestPersistencia(unittest.TestCase):
    def setUp(self):
        self._pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self._pasta.cleanup)
        self.caminho = str(Path(self._pasta.name) / "luau.db")

    def iniciar(self):
        """Cria uma aplicação nova, como se o servidor tivesse sido reiniciado."""
        return create_app(TesteConfig, database=self.caminho)

    def test_dados_sobrevivem_ao_reinicio(self):
        antes = self.iniciar()
        popular(antes.extensions["luau"])
        cliente = antes.test_client()
        cliente.post("/pessoas/convidados/novo", data={
            "nome": "Fernanda", "idade": "27", "telefone": "8498",
            "email": "fer@email.com", "confirmado": "on"})
        cliente.post("/itens/materiais/novo", data={
            "nome": "Toalhas", "quantidade": "12", "categoria": "Material",
            "reutilizavel": "on"})
        resumo_antes = antes.extensions["luau"].resumo.montar()
        del antes, cliente

        depois = self.iniciar()                      # "reiniciou o servidor"
        servicos = depois.extensions["luau"]
        self.assertEqual(servicos.resumo.montar(), resumo_antes)
        nomes = [c.nome for c in servicos.pessoas.listar_convidados()]
        self.assertIn("Fernanda", nomes)
        self.assertTrue(next(c for c in servicos.pessoas.listar_convidados()
                             if c.nome == "Fernanda").confirmado)
        self.assertIn("Toalhas", [i.nome for i in servicos.itens.listar()])
        self.assertEqual(servicos.inscricoes.contar(), 3)
        self.assertIn("Fernanda", depois.test_client().get("/pessoas/convidados")
                      .get_data(as_text=True))

    def test_reiniciar_nao_apaga_nem_duplica_o_esquema(self):
        primeira = self.iniciar()
        popular(primeira.extensions["luau"])
        for _ in range(3):
            self.iniciar()
        self.assertEqual(self.iniciar().extensions["luau"].atividades.listar()[0].nome,
                         "Vôlei de Praia")
        self.assertEqual(len(self.iniciar().extensions["luau"].atividades.listar()), 5)

    def test_popular_exemplo_nao_sobrescreve_dados_existentes(self):
        servicos = self.iniciar().extensions["luau"]
        self.assertTrue(popular(servicos))
        self.assertFalse(popular(servicos))
        self.assertEqual(len(servicos.atividades.listar()), 5)


if __name__ == "__main__":
    unittest.main()
