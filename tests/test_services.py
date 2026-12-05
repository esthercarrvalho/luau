"""Services: casos de uso e regras de negócio, com o banco real (temporário)."""

from app.exceptions import (
    AtividadeLotadaError,
    DadoInvalidoError,
    ParticipanteDuplicadoError,
    QuantidadeInvalidaError,
    RegistroDuplicadoError,
    RegistroNaoEncontradoError,
)
from tests.base import BaseBanco


class BaseServicos(BaseBanco):
    def convidado(self, nome="Ana", email=None):
        email = email or f"{nome.lower()}@email.com"
        return self.servicos.pessoas.cadastrar_convidado(nome, 20, "8499", email)

    def atividade(self, nome="Karaokê", limite=2, tipo="Recreativa"):
        return self.servicos.atividades.cadastrar(nome, "20:00", limite, "Pendente", tipo)


class TestPessoaService(BaseServicos):
    def test_crud_de_convidado(self):
        s = self.servicos.pessoas
        ana = self.convidado("Ana")
        self.assertEqual(s.contar_convidados(), 1)
        editada = s.atualizar_convidado(ana.id, "Ana Maria", 21, "8400", "ana@email.com", True)
        self.assertEqual((editada.nome, editada.idade, editada.confirmado),
                         ("Ana Maria", 21, True))
        s.excluir_convidado(ana.id)
        self.assertEqual(s.contar_convidados(), 0)
        with self.assertRaises(RegistroNaoEncontradoError):
            s.obter_convidado(ana.id)

    def test_crud_de_organizador(self):
        s = self.servicos.pessoas
        org = s.cadastrar_organizador("Esther", 21, "1", "e@email.com", "Coordenação")
        editado = s.atualizar_organizador(org.id, "Esther", 22, "1", "e@email.com", "Música")
        self.assertEqual((editado.idade, editado.funcao), (22, "Música"))
        self.assertEqual(len(s.listar_organizadores("esth")), 1)
        s.excluir_organizador(org.id)
        self.assertEqual(s.contar_organizadores(), 0)

    def test_dados_invalidos_nao_chegam_ao_banco(self):
        with self.assertRaises(DadoInvalidoError):
            self.servicos.pessoas.cadastrar_convidado("", 20, "1", "a@a.com")
        self.assertEqual(self.servicos.pessoas.contar_convidados(), 0)

    def test_email_duplicado(self):
        self.convidado("Ana", "ana@email.com")
        with self.assertRaises(RegistroDuplicadoError):
            self.convidado("Outra", "ana@email.com")

    def test_convidado_nao_e_organizador(self):
        ana = self.convidado("Ana")
        with self.assertRaises(RegistroNaoEncontradoError):
            self.servicos.pessoas.obter_organizador(ana.id)


class TestAtividadeService(BaseServicos):
    def test_crud(self):
        s = self.servicos.atividades
        a = self.atividade("Karaokê", 5)
        editada = s.atualizar(a.id, "Karaokê 2", "21:00", 8, "Confirmada", "Esportiva")
        self.assertEqual((editada.nome, editada.tipo, editada.limite), ("Karaokê 2", "Esportiva", 8))
        s.excluir(a.id)
        with self.assertRaises(RegistroNaoEncontradoError):
            s.obter(a.id)

    def test_validacoes(self):
        s = self.servicos.atividades
        for args in (("", "20:00", 5, "Pendente", "Recreativa"),
                     ("X", "99:99", 5, "Pendente", "Recreativa"),
                     ("X", "20:00", 0, "Pendente", "Recreativa"),
                     ("X", "20:00", 5, "Outro", "Recreativa"),
                     ("X", "20:00", 5, "Pendente", "Outra")):
            with self.subTest(args=args):
                with self.assertRaises(DadoInvalidoError):
                    s.cadastrar(*args)
        self.assertEqual(s.listar(), [])

    def test_nome_duplicado(self):
        self.atividade("Karaokê")
        with self.assertRaises(RegistroDuplicadoError):
            self.atividade("karaokê")

    def test_nao_exclui_nem_reduz_limite_com_inscritos(self):
        a = self.atividade("Karaokê", 3)
        self.servicos.inscricoes.inscrever(self.convidado().id, a.id)
        with self.assertRaises(DadoInvalidoError):
            self.servicos.atividades.excluir(a.id)
        with self.assertRaises(DadoInvalidoError):
            self.servicos.atividades.atualizar(a.id, "Karaokê", "20:00", 0, "Pendente", "Recreativa")
        self.servicos.atividades.atualizar(a.id, "Karaokê", "20:00", 1, "Pendente", "Recreativa")


class TestInscricaoService(BaseServicos):
    def test_inscrever_ocupa_vaga(self):
        a = self.atividade(limite=2)
        inscricao = self.servicos.inscricoes.inscrever(self.convidado().id, a.id)
        self.assertEqual((inscricao.convidado_nome, inscricao.atividade_nome), ("Ana", "Karaokê"))
        self.assertEqual(self.servicos.atividades.obter(a.id).vagas, 1)

    def test_mesma_pessoa_nao_se_inscreve_duas_vezes(self):
        a = self.atividade()
        ana = self.convidado()
        self.servicos.inscricoes.inscrever(ana.id, a.id)
        with self.assertRaises(ParticipanteDuplicadoError):
            self.servicos.inscricoes.inscrever(ana.id, a.id)
        self.assertEqual(self.servicos.inscricoes.contar(), 1)

    def test_atividade_lotada(self):
        a = self.atividade(limite=1)
        self.servicos.inscricoes.inscrever(self.convidado("Ana").id, a.id)
        with self.assertRaises(AtividadeLotadaError):
            self.servicos.inscricoes.inscrever(self.convidado("Bia").id, a.id)
        self.assertTrue(self.servicos.atividades.obter(a.id).lotada)

    def test_cancelar_libera_a_vaga_automaticamente(self):
        a = self.atividade(limite=1)
        bia = self.convidado("Bia")
        inscricao = self.servicos.inscricoes.inscrever(self.convidado("Ana").id, a.id)
        self.servicos.inscricoes.cancelar(inscricao.id)
        self.assertEqual(self.servicos.atividades.obter(a.id).vagas, 1)
        self.servicos.inscricoes.inscrever(bia.id, a.id)       # a vaga voltou

    def test_cancelar_inscricao_inexistente(self):
        with self.assertRaises(RegistroNaoEncontradoError):
            self.servicos.inscricoes.cancelar(999)

    def test_convidado_ou_atividade_invalidos(self):
        a = self.atividade()
        with self.assertRaises(DadoInvalidoError):
            self.servicos.inscricoes.inscrever(999, a.id)
        with self.assertRaises(RegistroNaoEncontradoError):
            self.servicos.inscricoes.inscrever(self.convidado().id, 999)

    def test_organizador_nao_pode_se_inscrever(self):
        org = self.servicos.pessoas.cadastrar_organizador("Esther", 21, "1", "e@e.com", "X")
        with self.assertRaises(DadoInvalidoError):
            self.servicos.inscricoes.inscrever(org.id, self.atividade().id)

    def test_excluir_convidado_remove_as_inscricoes_dele(self):
        a = self.atividade(limite=1)
        ana = self.convidado()
        self.servicos.inscricoes.inscrever(ana.id, a.id)
        self.servicos.pessoas.excluir_convidado(ana.id)
        self.assertEqual(self.servicos.inscricoes.contar(), 0)
        self.assertEqual(self.servicos.atividades.obter(a.id).vagas, 1)

    def test_filtros_da_listagem(self):
        k, v = self.atividade("Karaokê"), self.atividade("Vôlei", tipo="Esportiva")
        ana, bia = self.convidado("Ana"), self.convidado("Bia")
        self.servicos.inscricoes.inscrever(ana.id, k.id)
        self.servicos.inscricoes.inscrever(bia.id, v.id)
        self.assertEqual(len(self.servicos.inscricoes.listar()), 2)
        self.assertEqual([i.convidado_nome for i in self.servicos.inscricoes.listar(atividade_id=v.id)], ["Bia"])
        self.assertEqual([i.atividade_nome for i in self.servicos.inscricoes.listar("ana")], ["Karaokê"])


class TestItemService(BaseServicos):
    def test_cadastrar_cada_categoria(self):
        s = self.servicos.itens
        s.cadastrar("Alimento", "Pão", 10, validade="2026-12-31", vegetariano=True)
        s.cadastrar("Bebida", "Suco", 5, volume_ml=300, alcoolica=False)
        s.cadastrar("Material", "Mesa", 2, reutilizavel=True)
        self.assertEqual(s.contar_alimentos_e_bebidas(), 2)
        self.assertEqual(s.contar_materiais(), 1)
        self.assertEqual(s.somar_unidades_alimentos_e_bebidas(), 15)
        self.assertEqual(s.somar_unidades_materiais(), 2)

    def test_nao_aceita_dois_itens_com_o_mesmo_nome(self):
        s = self.servicos.itens
        s.cadastrar("Material", "Mesa", 2, reutilizavel=True)
        with self.assertRaises(RegistroDuplicadoError):
            s.cadastrar("Alimento", "mesa", 1, validade=None, vegetariano=False)

    def test_categoria_ou_campos_invalidos(self):
        s = self.servicos.itens
        with self.assertRaises(DadoInvalidoError):
            s.cadastrar("Brinquedo", "Bola", 1)
        with self.assertRaises(DadoInvalidoError):
            s.cadastrar("Bebida", "Suco", 1, reutilizavel=True)
        with self.assertRaises(QuantidadeInvalidaError):
            s.cadastrar("Material", "Mesa", -1, reutilizavel=True)
        with self.assertRaises(DadoInvalidoError):
            s.cadastrar("Bebida", "Suco", 1, volume_ml=0, alcoolica=False)
        self.assertEqual(s.listar(), [])

    def test_atualizar_e_excluir(self):
        s = self.servicos.itens
        suco = s.cadastrar("Bebida", "Suco", 5, volume_ml=300, alcoolica=False)
        novo = s.atualizar(suco.id, "Suco de uva", 8, volume_ml=500, alcoolica=True)
        self.assertEqual((novo.nome, novo.quantidade, novo.volume_ml, novo.alcoolica),
                         ("Suco de uva", 8, 500, True))
        s.excluir(suco.id)
        with self.assertRaises(RegistroNaoEncontradoError):
            s.obter(suco.id)

    def test_estoque(self):
        s = self.servicos.itens
        mesa = s.cadastrar("Material", "Mesa", 5, reutilizavel=True)
        self.assertEqual(s.ajustar_estoque(mesa.id, "adicionar", 3).quantidade, 8)
        self.assertEqual(s.ajustar_estoque(mesa.id, "retirar", 8).quantidade, 0)
        with self.assertRaises(QuantidadeInvalidaError):
            s.ajustar_estoque(mesa.id, "retirar", 1)
        with self.assertRaises(DadoInvalidoError):
            s.ajustar_estoque(mesa.id, "dobrar", 1)
        self.assertEqual(s.obter(mesa.id).quantidade, 0)


class TestResumoService(BaseServicos):
    def test_resumo_acompanha_o_banco(self):
        a = self.atividade(limite=1)
        self.servicos.atividades.cadastrar("Outra", "10:00", 5, "Confirmada", "Esportiva")
        self.servicos.inscricoes.inscrever(self.convidado().id, a.id)
        self.servicos.pessoas.cadastrar_organizador("Esther", 21, "1", "e@e.com", "X")
        self.servicos.itens.cadastrar("Material", "Mesa", 4, reutilizavel=True)
        r = self.servicos.resumo.montar()
        self.assertEqual((r.convidados, r.organizadores, r.atividades), (1, 1, 2))
        self.assertEqual((r.atividades_confirmadas, r.atividades_lotadas, r.inscricoes), (1, 1, 1))
        self.assertEqual((r.materiais, r.unidades_materiais), (1, 4))
