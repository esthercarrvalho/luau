"""Repositories: CRUD completo no banco e regras garantidas pelo próprio banco."""

import sqlite3

from app.exceptions import (
    AtividadeLotadaError,
    DadoInvalidoError,
    ErroDePersistenciaError,
    ParticipanteDuplicadoError,
    RegistroDuplicadoError,
)
from app.models.alimento import Alimento
from app.models.atividade import criar_atividade
from app.models.bebida import Bebida
from app.models.convidado import Convidado
from app.models.inscricao import Inscricao
from app.models.material import Material
from app.models.organizador import Organizador
from app.repositories.atividade_repository import AtividadeRepository
from app.repositories.conexao import conexao
from app.repositories.inscricao_repository import InscricaoRepository
from app.repositories.item_repository import ItemRepository
from app.repositories.pessoa_repository import PessoaRepository
from tests.base import BaseBanco


class TestPessoaRepository(BaseBanco):
    def setUp(self):
        super().setUp()
        self.repo = PessoaRepository(self.caminho)

    def test_criar_listar_e_buscar(self):
        self.repo.criar(Convidado("Bia", 22, "2", "bia@email.com"))
        self.repo.criar(Convidado("Ana Souza", 20, "1", "ana@email.com"))
        self.repo.criar(Organizador("Esther", 21, "3", "e@email.com", "Coordenação"))
        self.assertEqual([p.nome for p in self.repo.listar("convidado")],
                         ["Ana Souza", "Bia"])
        self.assertEqual([p.nome for p in self.repo.listar("convidado", "souza")],
                         ["Ana Souza"])
        self.assertEqual([p.funcao for p in self.repo.listar("organizador")],
                         ["Coordenação"])

    def test_criar_devolve_objeto_com_id(self):
        pessoa = self.repo.criar(Convidado("Ana", 20, "1", "ana@email.com"))
        self.assertIsNotNone(pessoa.id)
        self.assertEqual(self.repo.obter(pessoa.id).email, "ana@email.com")

    def test_email_duplicado_ignora_maiusculas(self):
        self.repo.criar(Convidado("Ana", 20, "1", "ana@email.com"))
        with self.assertRaises(RegistroDuplicadoError):
            self.repo.criar(Convidado("Outra", 30, "2", "ANA@email.com"))

    def test_atualizar(self):
        pessoa = self.repo.criar(Convidado("Ana", 20, "1", "ana@email.com"))
        pessoa.atualizar_dados(nome="Ana Maria", idade=21)
        pessoa.confirmar_presenca()
        self.assertTrue(self.repo.atualizar(pessoa.id, pessoa))
        gravada = self.repo.obter(pessoa.id)
        self.assertEqual((gravada.nome, gravada.idade, gravada.confirmado),
                         ("Ana Maria", 21, True))

    def test_atualizar_para_email_ja_usado(self):
        self.repo.criar(Convidado("Ana", 20, "1", "ana@email.com"))
        bia = self.repo.criar(Convidado("Bia", 20, "2", "bia@email.com"))
        bia.atualizar_dados(email="ana@email.com")
        with self.assertRaises(RegistroDuplicadoError):
            self.repo.atualizar(bia.id, bia)

    def test_excluir_e_contar(self):
        pessoa = self.repo.criar(Convidado("Ana", 20, "1", "ana@email.com"))
        self.assertEqual(self.repo.contar("convidado"), 1)
        self.assertTrue(self.repo.excluir(pessoa.id))
        self.assertIsNone(self.repo.obter(pessoa.id))
        self.assertFalse(self.repo.excluir(pessoa.id))
        self.assertEqual(self.repo.contar("convidado"), 0)

    def test_obter_respeita_o_tipo(self):
        org = self.repo.criar(Organizador("Esther", 21, "3", "e@email.com", "X"))
        self.assertIsNone(self.repo.obter(org.id, "convidado"))
        self.assertIsNotNone(self.repo.obter(org.id, "organizador"))

    def test_busca_trata_curingas_do_like_como_texto(self):
        self.repo.criar(Convidado("Ana", 20, "1", "ana@email.com"))
        self.assertEqual(self.repo.listar("convidado", "%"), [])


class TestAtividadeRepository(BaseBanco):
    def setUp(self):
        super().setUp()
        self.repo = AtividadeRepository(self.caminho)

    def nova(self, nome="Karaokê", limite=10, tipo="Recreativa"):
        return self.repo.criar(criar_atividade(tipo, nome, "20:00", limite, "Pendente"))

    def test_crud(self):
        criada = self.nova()
        self.assertEqual((criada.tipo, criada.ocupadas, criada.vagas), ("Recreativa", 0, 10))
        editada = criar_atividade("Esportiva", "Karaokê Noturno", "21:30", 15, "Confirmada")
        self.assertTrue(self.repo.atualizar(criada.id, editada))
        lida = self.repo.obter(criada.id)
        self.assertEqual((lida.nome, lida.tipo, lida.horario, lida.limite, lida.status),
                         ("Karaokê Noturno", "Esportiva", "21:30", 15, "Confirmada"))
        self.assertTrue(self.repo.excluir(criada.id))
        self.assertIsNone(self.repo.obter(criada.id))

    def test_nome_unico_ignora_maiusculas(self):
        self.nova("Karaokê")
        for repetido in ("karaokê", "KARAOKÊ"):   # inclui letra acentuada
            with self.subTest(nome=repetido):
                with self.assertRaises(RegistroDuplicadoError):
                    self.nova(repetido)

    def test_renomear_para_nome_de_outra_atividade_e_recusado(self):
        self.nova("Karaokê")
        outra = self.nova("Vôlei")
        with self.assertRaises(RegistroDuplicadoError):
            self.repo.atualizar(outra.id, criar_atividade(
                "Recreativa", "KARAOKÊ", "20:00", 10, "Pendente"))
        # manter o próprio nome (só trocando maiúsculas) é permitido
        self.assertTrue(self.repo.atualizar(outra.id, criar_atividade(
            "Recreativa", "VÔLEI", "20:00", 10, "Pendente")))

    def test_listar_busca_por_nome(self):
        self.nova("Vôlei de Praia")
        self.nova("Karaokê")
        self.assertEqual([a.nome for a in self.repo.listar("kara")], ["Karaokê"])


class TestItemRepository(BaseBanco):
    def setUp(self):
        super().setUp()
        self.repo = ItemRepository(self.caminho)

    def test_crud_das_tres_categorias(self):
        alimento = self.repo.criar(Alimento("Pão", 10, "2026-12-31", True))
        bebida = self.repo.criar(Bebida("Suco", 5, 300, False))
        material = self.repo.criar(Material("Mesa", 2, True))

        self.assertEqual((alimento.validade, alimento.vegetariano), ("2026-12-31", True))
        self.assertEqual((bebida.volume_ml, bebida.alcoolica), (300, False))
        self.assertTrue(material.reutilizavel)
        self.assertIsInstance(self.repo.obter(bebida.id), Bebida)

        bebida.adicionar(5)
        self.assertTrue(self.repo.atualizar(bebida.id, bebida))
        self.assertEqual(self.repo.obter(bebida.id).quantidade, 10)

        self.assertTrue(self.repo.excluir(material.id))
        self.assertIsNone(self.repo.obter(material.id))

    def test_nome_unico_sem_diferenciar_maiusculas(self):
        self.repo.criar(Material("Mesa", 1))
        with self.assertRaises(RegistroDuplicadoError):
            self.repo.criar(Alimento("MESA", 1))
        self.repo.criar(Alimento("Água", 1))
        with self.assertRaises(RegistroDuplicadoError):
            self.repo.criar(Bebida("ÁGUA", 1, 500))   # acento também conta

    def test_filtro_por_categoria_busca_e_somas(self):
        self.repo.criar(Alimento("Pão", 10))
        self.repo.criar(Bebida("Suco", 5, 300))
        self.repo.criar(Material("Mesa", 2))
        self.assertEqual([i.nome for i in self.repo.listar(("Bebida",))], ["Suco"])
        self.assertEqual(len(self.repo.listar(("Alimento", "Bebida"))), 2)
        self.assertEqual([i.nome for i in self.repo.listar((), "me")], ["Mesa"])
        self.assertEqual(self.repo.contar(("Alimento", "Bebida")), 2)
        self.assertEqual(self.repo.somar_unidades(("Alimento", "Bebida")), 15)
        self.assertEqual(self.repo.somar_unidades(("Material",)), 2)


class TestInscricaoRepository(BaseBanco):
    def setUp(self):
        super().setUp()
        self.pessoas = PessoaRepository(self.caminho)
        self.atividades = AtividadeRepository(self.caminho)
        self.repo = InscricaoRepository(self.caminho)
        self.ana = self.pessoas.criar(Convidado("Ana", 20, "1", "ana@email.com"))
        self.bia = self.pessoas.criar(Convidado("Bia", 20, "2", "bia@email.com"))
        self.atividade = self.atividades.criar(
            criar_atividade("Recreativa", "Karaokê", "20:00", 1, "Pendente"))

    def inscrever(self, convidado, atividade):
        inscricao = Inscricao(convidado, atividade)
        inscricao.registrar()
        return self.repo.criar(inscricao)

    def test_criar_listar_e_excluir(self):
        inscricao = self.inscrever(self.ana, self.atividade)
        self.assertEqual((inscricao.convidado_nome, inscricao.atividade_nome),
                         ("Ana", "Karaokê"))
        self.assertEqual(inscricao.atividade.ocupadas, 1)
        self.assertEqual(self.repo.contar(), 1)
        self.assertEqual(len(self.repo.listar("ana")), 1)
        self.assertTrue(self.repo.excluir(inscricao.id))
        self.assertEqual(self.atividades.obter(self.atividade.id).ocupadas, 0)

    def test_banco_recusa_inscricao_duplicada(self):
        self.inscrever(self.ana, self.atividade)
        maior = self.atividades.criar(
            criar_atividade("Recreativa", "Outra", "21:00", 5, "Pendente"))
        self.inscrever(self.ana, maior)
        with self.assertRaises(ParticipanteDuplicadoError):
            self.inscrever(self.ana, self.atividades.obter(maior.id))

    def test_banco_recusa_inscricao_em_atividade_lotada(self):
        desatualizada = self.atividades.obter(self.atividade.id)   # ainda com 0 inscritos
        self.inscrever(self.ana, self.atividade)
        with self.assertRaises(AtividadeLotadaError):
            self.inscrever(self.bia, desatualizada)

    def test_banco_recusa_organizador_inscrito(self):
        org = self.pessoas.criar(Organizador("Esther", 21, "3", "e@email.com", "X"))
        with self.assertRaises(DadoInvalidoError):
            self.repo.criar(Inscricao(Convidado("Falso", 1, "1", "f@f.com", id=org.id),
                                      self.atividade))

    def test_apagar_convidado_apaga_as_inscricoes_dele(self):
        self.inscrever(self.ana, self.atividade)
        self.pessoas.excluir(self.ana.id)
        self.assertEqual(self.repo.contar(), 0)

    def test_banco_recusa_apagar_atividade_com_inscritos(self):
        self.inscrever(self.ana, self.atividade)
        with self.assertRaises(DadoInvalidoError):
            self.atividades.excluir(self.atividade.id)

    def test_banco_recusa_reduzir_limite_abaixo_dos_inscritos(self):
        self.inscrever(self.ana, self.atividade)
        menor = criar_atividade("Recreativa", "Karaokê", "20:00", 1, "Pendente")
        with conexao(self.caminho) as con:
            with self.assertRaises(sqlite3.IntegrityError):
                con.execute("UPDATE atividades SET limite = 0 WHERE id = ?",
                            (self.atividade.id,))
        self.assertEqual(menor.limite, 1)


class TestFalhasTecnicas(BaseBanco):
    def test_falha_do_banco_vira_excecao_do_sistema_sem_expor_detalhes(self):
        repo = PessoaRepository("/pasta/que/nao/existe/luau.db")
        with self.assertLogs("app.repositories.conexao", level="ERROR"):
            with self.assertRaises(ErroDePersistenciaError) as contexto:
                repo.listar("convidado")
        self.assertNotIn("pasta", str(contexto.exception))
        self.assertNotIn("sqlite", str(contexto.exception).lower())
