import gc
import tempfile
import unittest
from pathlib import Path

import app.database as database
from app.database import criar_tabelas
from app.models.convidado import Convidado
from app.models.organizador import Organizador
from app.repositories.pessoa_repository import PessoaRepository
from excecoes import DadoInvalidoError


class TestPessoaRepository(unittest.TestCase):

    def setUp(self):
        # Banco temporário: não mexe no luau.db de verdade
        self.pasta = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.caminho_original = database.CAMINHO_BANCO
        database.CAMINHO_BANCO = Path(self.pasta.name) / "teste.db"
        criar_tabelas()
        self.repo = PessoaRepository()

    def tearDown(self):
        database.CAMINHO_BANCO = self.caminho_original
        gc.collect()
        self.pasta.cleanup()

    def test_criar_e_listar(self):
        self.repo.criar(Convidado("Ana", 20, "84999999999", "ana@email.com"))
        self.repo.criar(Convidado("Bia", 22, "84988888888", "bia@email.com"))
        nomes = [p.nome for p in self.repo.listar()]
        self.assertEqual(nomes, ["Ana", "Bia"])

    def test_buscar_por_nome(self):
        self.repo.criar(Convidado("Ana Souza", 20, "84999999999", "ana@email.com"))
        self.repo.criar(Convidado("Bia", 22, "84988888888", "bia@email.com"))
        resultado = self.repo.buscar_por_nome("Ana")
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0].email, "ana@email.com")

    def test_email_duplicado(self):
        self.repo.criar(Convidado("Ana", 20, "84999999999", "ana@email.com"))
        with self.assertRaises(DadoInvalidoError):
            self.repo.criar(Convidado("Outra", 30, "84977777777", "ana@email.com"))

    def test_editar(self):
        self.repo.criar(Convidado("Ana", 20, "84999999999", "ana@email.com"))
        self.repo.editar("ana@email.com", nome="Ana Maria", idade=21)
        pessoa = self.repo.buscar_por_email("ana@email.com")
        self.assertEqual(pessoa.nome, "Ana Maria")
        self.assertEqual(pessoa.idade, 21)

    def test_excluir(self):
        self.repo.criar(Convidado("Ana", 20, "84999999999", "ana@email.com"))
        self.assertTrue(self.repo.excluir("ana@email.com"))
        self.assertIsNone(self.repo.buscar_por_email("ana@email.com"))
        self.assertFalse(self.repo.excluir("ana@email.com"))

    def test_organizador_mantem_funcao(self):
        self.repo.criar(
            Organizador("Bia", 30, "84988888888", "bia@email.com", "Coordenadora")
        )
        pessoa = self.repo.buscar_por_email("bia@email.com")
        self.assertIsInstance(pessoa, Organizador)
        self.assertEqual(pessoa.funcao, "Coordenadora")

    def test_confirmacao_persiste(self):
        self.repo.criar(Convidado("Ana", 20, "84999999999", "ana@email.com"))
        self.repo.atualizar_confirmacao("ana@email.com", True)
        pessoa = self.repo.buscar_por_email("ana@email.com")
        self.assertTrue(pessoa.confirmado)

    def test_dados_continuam_salvos_com_novo_repository(self):
        self.repo.criar(Convidado("Ana", 20, "84999999999", "ana@email.com"))
        outro_repo = PessoaRepository()  # simula reiniciar o sistema
        self.assertEqual(len(outro_repo.listar()), 1)


if __name__ == "__main__":
    unittest.main()