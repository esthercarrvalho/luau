import gc
import tempfile
import unittest
from pathlib import Path

import app.database as database
from app.database import criar_tabelas
from app.models.atividade import AtividadeEsportiva, AtividadeRecreativa
from app.models.convidado import Convidado
from app.repositories.atividade_repository import AtividadeRepository
from app.repositories.pessoa_repository import PessoaRepository
from excecoes import (
    AtividadeLotadaError,
    DadoInvalidoError,
    ParticipanteDuplicadoError,
)


class TestAtividadeRepository(unittest.TestCase):

    def setUp(self):
        # Banco temporário: não mexe no luau.db de verdade
        self.pasta = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.caminho_original = database.CAMINHO_BANCO
        database.CAMINHO_BANCO = Path(self.pasta.name) / "teste.db"
        criar_tabelas()
        self.repo = AtividadeRepository()
        self.pessoas = PessoaRepository()
        self.pessoas.criar(Convidado("Ana", 20, "84999999999", "ana@email.com"))
        self.pessoas.criar(Convidado("Bia", 22, "84988888888", "bia@email.com"))

    def tearDown(self):
        database.CAMINHO_BANCO = self.caminho_original
        gc.collect()
        self.pasta.cleanup()

    def test_criar_e_listar(self):
        self.repo.criar(AtividadeRecreativa("Pira-pega", 5))
        self.repo.criar(AtividadeEsportiva("Futebol", 10))
        atividades = self.repo.listar()
        self.assertEqual([a.nome for a in atividades], ["Futebol", "Pira-pega"])
        self.assertIsInstance(atividades[0], AtividadeEsportiva)
        self.assertIsInstance(atividades[1], AtividadeRecreativa)

    def test_nome_duplicado(self):
        self.repo.criar(AtividadeRecreativa("Pira-pega", 5))
        with self.assertRaises(DadoInvalidoError):
            self.repo.criar(AtividadeEsportiva("Pira-pega", 3))

    def test_buscar_por_nome(self):
        self.repo.criar(AtividadeRecreativa("Pira-pega", 5))
        self.repo.criar(AtividadeEsportiva("Futebol", 10))
        resultado = self.repo.buscar_por_nome("fut")
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0].nome, "Futebol")

    def test_editar(self):
        self.repo.criar(AtividadeRecreativa("Pira-pega", 5))
        self.repo.editar("Pira-pega", novo_nome="Pique-esconde", vagas=8)
        atividade = self.repo.obter("Pique-esconde")
        self.assertEqual(atividade.vagas, 8)
        self.assertIsNone(self.repo.obter("Pira-pega"))

    def test_editar_vagas_menor_que_inscritos(self):
        self.repo.criar(AtividadeRecreativa("Pira-pega", 2))
        self.repo.inscrever("Pira-pega", "ana@email.com")
        self.repo.inscrever("Pira-pega", "bia@email.com")
        with self.assertRaises(AtividadeLotadaError):
            self.repo.editar("Pira-pega", vagas=1)

    def test_excluir(self):
        self.repo.criar(AtividadeRecreativa("Pira-pega", 5))
        self.assertTrue(self.repo.excluir("Pira-pega"))
        self.assertIsNone(self.repo.obter("Pira-pega"))
        self.assertFalse(self.repo.excluir("Pira-pega"))

    def test_inscrever_ocupa_vaga(self):
        self.repo.criar(AtividadeRecreativa("Pira-pega", 2))
        self.repo.inscrever("Pira-pega", "ana@email.com")
        atividade = self.repo.obter("Pira-pega")
        self.assertEqual(atividade.vagas_disponiveis, 1)
        self.assertEqual(atividade.participantes[0].email, "ana@email.com")

    def test_atividade_lotada(self):
        self.repo.criar(AtividadeRecreativa("Pira-pega", 1))
        self.repo.inscrever("Pira-pega", "ana@email.com")
        with self.assertRaises(AtividadeLotadaError):
            self.repo.inscrever("Pira-pega", "bia@email.com")

    def test_inscricao_duplicada(self):
        self.repo.criar(AtividadeRecreativa("Pira-pega", 3))
        self.repo.inscrever("Pira-pega", "ana@email.com")
        with self.assertRaises(ParticipanteDuplicadoError):
            self.repo.inscrever("Pira-pega", "ana@email.com")

    def test_convidado_inexistente(self):
        self.repo.criar(AtividadeRecreativa("Pira-pega", 3))
        with self.assertRaises(DadoInvalidoError):
            self.repo.inscrever("Pira-pega", "ninguem@email.com")

    def test_desinscrever_libera_vaga(self):
        self.repo.criar(AtividadeRecreativa("Pira-pega", 1))
        self.repo.inscrever("Pira-pega", "ana@email.com")
        self.assertTrue(self.repo.desinscrever("Pira-pega", "ana@email.com"))
        self.assertTrue(self.repo.obter("Pira-pega").verificar_vagas())

    def test_inscricoes_continuam_salvas_com_novo_repository(self):
        self.repo.criar(AtividadeRecreativa("Pira-pega", 2))
        self.repo.inscrever("Pira-pega", "ana@email.com")
        outro_repo = AtividadeRepository()  # simula reiniciar o sistema
        atividade = outro_repo.obter("Pira-pega")
        self.assertEqual(len(atividade.participantes), 1)


if __name__ == "__main__":
    unittest.main()