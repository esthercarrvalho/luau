"""Models: validações, encapsulamento e exceções personalizadas."""

import unittest

from app.exceptions import (
    AtividadeLotadaError,
    DadoInvalidoError,
    EventoError,
    QuantidadeInvalidaError,
)
from app.models.alimento import Alimento
from app.models.atividade import AtividadeEsportiva, AtividadeRecreativa, criar_atividade
from app.models.bebida import Bebida
from app.models.convidado import Convidado
from app.models.inscricao import Inscricao
from app.models.item import Item
from app.models.material import Material
from app.models.organizador import Organizador
from app.models.pessoa import Pessoa


class TestPessoas(unittest.TestCase):
    def test_convidado_valido(self):
        c = Convidado("  Ana  ", 22, "8499", "ana@email.com")
        self.assertEqual(c.nome, "Ana")
        self.assertFalse(c.confirmado)
        self.assertEqual(c.confirmar_presenca(), "Presença confirmada!")
        self.assertTrue(c.confirmado)

    def test_dados_invalidos_levantam_excecao_do_sistema(self):
        invalidos = (
            ("", 20, "1", "a@b.com"), ("Ana", -1, "1", "a@b.com"),
            ("Ana", "20", "1", "a@b.com"), ("Ana", True, "1", "a@b.com"),
            ("Ana", 20, " ", "a@b.com"), ("Ana", 20, "1", "sem-arroba"),
            ("Ana", 20, "1", "a@b"), ("Ana", 200, "1", "a@b.com"),
        )
        for dados in invalidos:
            with self.subTest(dados=dados):
                with self.assertRaises(DadoInvalidoError):
                    Convidado(*dados)

    def test_excecoes_herdam_de_evento_error(self):
        with self.assertRaises(EventoError):
            Convidado("", 20, "1", "a@b.com")

    def test_atributos_sao_privados_e_somente_leitura(self):
        c = Convidado("Ana", 22, "8499", "ana@email.com")
        self.assertFalse(hasattr(c, "nome_") or "_nome" in vars(c))
        with self.assertRaises(AttributeError):
            c.nome = "Outra"
        with self.assertRaises(AttributeError):
            c.confirmado = True

    def test_atualizar_dados_nao_aplica_nada_se_algum_campo_for_invalido(self):
        c = Convidado("Ana", 22, "8499", "ana@email.com")
        with self.assertRaises(DadoInvalidoError):
            c.atualizar_dados(nome="Nova", idade=-5)
        self.assertEqual(c.nome, "Ana")
        c.atualizar_dados(nome="Nova", idade=30)
        self.assertEqual((c.nome, c.idade), ("Nova", 30))

    def test_organizador_exige_funcao_e_herda_de_pessoa(self):
        with self.assertRaises(DadoInvalidoError):
            Organizador("Esther", 21, "1", "e@e.com", " ")
        o = Organizador("Esther", 21, "1", "e@e.com", "Coordenação")
        self.assertIsInstance(o, Pessoa)
        self.assertIn("Função: Coordenação", o.exibir_dados())

    def test_organizador_cadastra_convidados_sem_duplicar(self):
        o = Organizador("Esther", 21, "1", "e@e.com", "Coordenação")
        c = Convidado("Ana", 22, "8499", "ana@email.com")
        o.cadastrar_convidado(c)
        with self.assertRaises(DadoInvalidoError):
            o.cadastrar_convidado(c)
        with self.assertRaises(DadoInvalidoError):
            o.cadastrar_convidado("não é convidado")
        self.assertEqual(o.remover_convidado("ana@email.com"),
                         "Convidado removido com sucesso!")


class TestAtividade(unittest.TestCase):
    def test_subclasses_e_polimorfismo(self):
        e = criar_atividade("Esportiva", "Vôlei", "15:00", 10)
        r = criar_atividade("Recreativa", "Karaokê", "20:00", 10)
        self.assertIsInstance(e, AtividadeEsportiva)
        self.assertIsInstance(r, AtividadeRecreativa)
        self.assertIn("Esportiva", e.exibir_dados())
        self.assertIn("Recreativa", r.exibir_dados())

    def test_tipo_invalido(self):
        with self.assertRaises(DadoInvalidoError):
            criar_atividade("Outra", "X", "15:00", 10)

    def test_validacoes(self):
        for nome, horario, limite, status in (
            ("", "15:00", 10, "Pendente"), ("X", "25:00", 10, "Pendente"),
            ("X", "1500", 10, "Pendente"), ("X", "15:00", 0, "Pendente"),
            ("X", "15:00", -1, "Pendente"), ("X", "15:00", "10", "Pendente"),
            ("X", "15:00", 10, "Cancelada"),
        ):
            with self.subTest(nome=nome, horario=horario, limite=limite, status=status):
                with self.assertRaises(DadoInvalidoError):
                    criar_atividade("Esportiva", nome, horario, limite, status)

    def test_vagas_e_lotacao(self):
        a = criar_atividade("Recreativa", "Karaokê", "20:00", 2)
        a.reservar_vaga()
        a.reservar_vaga()
        self.assertTrue(a.lotada)
        with self.assertRaises(AtividadeLotadaError):
            a.reservar_vaga()
        a.liberar_vaga()
        self.assertEqual(a.vagas, 1)

    def test_limite_nao_pode_ficar_abaixo_dos_inscritos(self):
        a = criar_atividade("Recreativa", "Karaokê", "20:00", 3, ocupadas=2)
        with self.assertRaises(DadoInvalidoError):
            a.atualizar_dados(limite=1)
        self.assertEqual(a.limite, 3)


class TestItens(unittest.TestCase):
    def test_item_e_abstrato(self):
        with self.assertRaises(TypeError):
            Item("X", 1)

    def test_polimorfismo_do_descrever(self):
        itens = [Alimento("Coxinha", 50, "2026-10-30", False),
                 Bebida("Suco", 20, 300, False), Material("Cones", 10, True)]
        self.assertEqual([i.categoria for i in itens], ["Alimento", "Bebida", "Material"])
        self.assertTrue(all(i.descrever().startswith("[" + i.categoria) for i in itens))

    def test_quantidade_invalida(self):
        for valor in (-1, "5", 1.5, True):
            with self.subTest(valor=valor):
                with self.assertRaises(QuantidadeInvalidaError):
                    Material("Bola", valor)

    def test_estoque(self):
        suco = Bebida("Suco", 20, 300)
        suco.retirar(5)
        suco.adicionar(10)
        self.assertEqual(suco.quantidade, 25)
        self.assertEqual(suco.volume_total_ml(), 7500)
        with self.assertRaises(QuantidadeInvalidaError):
            suco.retirar(999)
        with self.assertRaises(QuantidadeInvalidaError):
            suco.adicionar(-3)
        self.assertEqual(suco.quantidade, 25)

    def test_nome_e_volume_invalidos(self):
        with self.assertRaises(DadoInvalidoError):
            Material("  ", 1)
        with self.assertRaises(DadoInvalidoError):
            Bebida("Suco", 1, 0)
        with self.assertRaises(DadoInvalidoError):
            Alimento("Pão", 1, "31/12/2026")

    def test_atributos_especificos_sao_privados(self):
        for obj, atributo in ((Alimento("Pão", 1), "vegetariano"),
                              (Bebida("Suco", 1, 300), "volume_ml"),
                              (Material("Mesa", 1), "reutilizavel")):
            with self.subTest(atributo=atributo):
                with self.assertRaises(AttributeError):
                    setattr(obj, atributo, 1)


class TestInscricao(unittest.TestCase):
    def setUp(self):
        self.convidado = Convidado("Ana", 22, "8499", "ana@email.com", id=1)
        self.atividade = criar_atividade("Recreativa", "Karaokê", "20:00", 1, id=1)

    def test_exige_convidado_e_atividade(self):
        with self.assertRaises(DadoInvalidoError):
            Inscricao(None, self.atividade)
        with self.assertRaises(DadoInvalidoError):
            Inscricao(self.convidado, None)

    def test_registrar_ocupa_vaga_e_cancelar_libera(self):
        inscricao = Inscricao(self.convidado, self.atividade)
        inscricao.registrar()
        self.assertTrue(inscricao.registrada)
        self.assertTrue(self.atividade.lotada)
        inscricao.cancelar()
        self.assertEqual(self.atividade.vagas, 1)

    def test_nao_registra_duas_vezes_nem_cancela_sem_registrar(self):
        inscricao = Inscricao(self.convidado, self.atividade)
        with self.assertRaises(DadoInvalidoError):
            inscricao.cancelar()
        inscricao.registrar()
        with self.assertRaises(DadoInvalidoError):
            inscricao.registrar()

    def test_atividade_lotada(self):
        Inscricao(self.convidado, self.atividade).registrar()
        outro = Convidado("Bia", 20, "1", "bia@email.com", id=2)
        with self.assertRaises(AtividadeLotadaError):
            Inscricao(outro, self.atividade).registrar()


if __name__ == "__main__":
    unittest.main()
