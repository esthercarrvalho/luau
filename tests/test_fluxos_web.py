"""Testes dos fluxos principais pela interface web (Esther).

Rodar com:  python -m unittest discover -s tests -t .

Enquanto os services reais não existem, os testes usam os services
provisórios em memória (app/services/_memoria.py), reiniciados a cada teste.
"""

import unittest

from app import create_app
from app.services import _memoria
from config import TesteConfig


class BaseWeb(unittest.TestCase):
    def setUp(self):
        _memoria.resetar()
        self.app = create_app(TesteConfig)
        self.cliente = self.app.test_client()

    def ids_atividade(self, nome):
        return next(i for i, d in _memoria.atividades.items() if d["nome"] == nome)

    def id_convidado(self, nome):
        return next(i for i, n in _memoria.convidados.items() if n == nome)

    def texto(self, resposta):
        return resposta.get_data(as_text=True)


class TestNavegacao(BaseWeb):
    def test_paginas_principais_abrem(self):
        for caminho in ("/", "/atividades/", "/atividades/nova", "/inscricoes/",
                        "/inscricoes/nova", "/resumo", "/pessoas/convidados",
                        "/itens/materiais"):
            with self.subTest(caminho=caminho):
                self.assertEqual(self.cliente.get(caminho).status_code, 200)

    def test_menu_aparece_com_item_ativo(self):
        html = self.texto(self.cliente.get("/atividades/"))
        self.assertIn('aria-label="Menu principal"', html)
        self.assertIn('aria-current="page"', html)

    def test_pagina_inexistente_mostra_mensagem_amigavel(self):
        resposta = self.cliente.get("/nao-existe")
        self.assertEqual(resposta.status_code, 404)
        self.assertIn("Página não encontrada", self.texto(resposta))


class TestAtividades(BaseWeb):
    def dados(self, **extra):
        base = {"nome": "Fogueira", "horario": "21:00", "limite": "10",
                "status": "Pendente", "tipo": "Recreativa"}
        return {**base, **extra}

    def test_listar_e_buscar_por_nome(self):
        html = self.texto(self.cliente.get("/atividades/?q=vôlei"))
        self.assertIn("Vôlei de Praia", html)
        self.assertNotIn("Karaokê", html)

    def test_cadastrar_atividade(self):
        resposta = self.cliente.post("/atividades/nova", data=self.dados(),
                                     follow_redirects=True)
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Atividade &#39;Fogueira&#39; cadastrada.", self.texto(resposta))
        self.assertIn("Fogueira", self.texto(resposta))

    def test_nome_vazio_mostra_erro_e_nao_cadastra(self):
        antes = len(_memoria.atividades)
        resposta = self.cliente.post("/atividades/nova", data=self.dados(nome="  "))
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("O nome da atividade não pode ser vazio.", self.texto(resposta))
        self.assertEqual(len(_memoria.atividades), antes)

    def test_limite_nao_numerico_mostra_erro(self):
        resposta = self.cliente.post("/atividades/nova", data=self.dados(limite="abc"))
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("número inteiro", self.texto(resposta))

    def test_limite_zero_ou_negativo_e_rejeitado_no_back_end(self):
        for limite in ("0", "-3"):
            with self.subTest(limite=limite):
                resposta = self.cliente.post("/atividades/nova",
                                             data=self.dados(limite=limite))
                self.assertEqual(resposta.status_code, 400)
                self.assertIn("maior que zero", self.texto(resposta))

    def test_horario_invalido_e_rejeitado(self):
        resposta = self.cliente.post("/atividades/nova", data=self.dados(horario="25:99"))
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("HH:MM", self.texto(resposta))

    def test_formulario_mantem_o_que_foi_digitado_apos_erro(self):
        html = self.texto(self.cliente.post(
            "/atividades/nova", data=self.dados(nome="Fogueira", limite="0")))
        self.assertIn('value="Fogueira"', html)

    def test_editar_atividade(self):
        atividade_id = self.ids_atividade("Karaokê")
        resposta = self.cliente.post(
            f"/atividades/{atividade_id}/editar",
            data=self.dados(nome="Karaokê Noturno", limite="40"),
            follow_redirects=True)
        self.assertIn("Atividade atualizada.", self.texto(resposta))
        self.assertIn("Karaokê Noturno", self.texto(resposta))

    def test_limite_menor_que_inscritos_e_rejeitado(self):
        atividade_id = self.ids_atividade("Vôlei de Praia")   # tem 1 inscrito
        self.cliente.post("/inscricoes/nova", data={
            "convidado": self.id_convidado("Diego Lima"), "atividade": atividade_id})
        resposta = self.cliente.post(
            f"/atividades/{atividade_id}/editar",
            data=self.dados(nome="Vôlei de Praia", limite="1"))
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("menor que o número de inscritos", self.texto(resposta))

    def test_excluir_atividade_sem_inscritos(self):
        atividade_id = self.ids_atividade("Futebol de Areia")
        resposta = self.cliente.post(f"/atividades/{atividade_id}/excluir",
                                     follow_redirects=True)
        self.assertIn("excluída", self.texto(resposta))
        self.assertNotIn(atividade_id, _memoria.atividades)

    def test_excluir_atividade_com_inscritos_mostra_erro(self):
        atividade_id = self.ids_atividade("Vôlei de Praia")
        resposta = self.cliente.post(f"/atividades/{atividade_id}/excluir",
                                     follow_redirects=True)
        self.assertIn("Cancele as inscrições", self.texto(resposta))
        self.assertIn(atividade_id, _memoria.atividades)

    def test_atividade_inexistente_retorna_404_com_mensagem(self):
        resposta = self.cliente.get("/atividades/9999/editar")
        self.assertEqual(resposta.status_code, 404)
        self.assertIn("Atividade não encontrada.", self.texto(resposta))


class TestInscricoes(BaseWeb):
    def inscrever(self, convidado, atividade, **extra):
        return self.cliente.post("/inscricoes/nova", data={
            "convidado": self.id_convidado(convidado),
            "atividade": self.ids_atividade(atividade)}, **extra)

    def test_inscrever_convidado(self):
        resposta = self.inscrever("Diego Lima", "Karaokê", follow_redirects=True)
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Diego Lima foi inscrito(a) em", self.texto(resposta))

    def test_inscricao_duplicada_mostra_mensagem(self):
        resposta = self.inscrever("Ana Silva", "Vôlei de Praia")   # já inscrita
        self.assertEqual(resposta.status_code, 409)
        self.assertIn("já está inscrito(a)", self.texto(resposta))

    def test_atividade_lotada_mostra_mensagem(self):
        atividade_id = self.ids_atividade("Karaokê")
        _memoria.atividades[atividade_id]["limite"] = 1
        self.inscrever("Ana Silva", "Karaokê")
        resposta = self.inscrever("Bruno Santos", "Karaokê")
        self.assertEqual(resposta.status_code, 409)
        self.assertIn("Sem vagas em", self.texto(resposta))

    def test_cancelar_libera_a_vaga(self):
        atividade_id = self.ids_atividade("Karaokê")
        _memoria.atividades[atividade_id]["limite"] = 1
        self.inscrever("Ana Silva", "Karaokê")
        inscricao_id = next(i for i, d in _memoria.inscricoes.items()
                            if d["atividade_id"] == atividade_id)

        resposta = self.cliente.post(f"/inscricoes/{inscricao_id}/cancelar",
                                     follow_redirects=True)
        self.assertIn("A vaga foi liberada.", self.texto(resposta))

        resposta = self.inscrever("Bruno Santos", "Karaokê", follow_redirects=True)
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("foi inscrito(a)", self.texto(resposta))

    def test_inscricao_sem_escolher_campos(self):
        resposta = self.cliente.post("/inscricoes/nova", data={"convidado": "", "atividade": ""})
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("Escolha o convidado e a atividade.", self.texto(resposta))

    def test_filtrar_inscricoes_por_atividade(self):
        atividade_id = self.ids_atividade("Caça ao Tesouro")
        html = self.texto(self.cliente.get(f"/inscricoes/?atividade={atividade_id}"))
        self.assertIn("Bruno Santos", html)
        self.assertNotIn("Carla Souza", html)

    def test_cancelar_inscricao_inexistente_retorna_404(self):
        resposta = self.cliente.post("/inscricoes/9999/cancelar")
        self.assertEqual(resposta.status_code, 404)
        self.assertIn("Inscrição não encontrada.", self.texto(resposta))


class TestResumo(BaseWeb):
    def test_resumo_mostra_os_totais(self):
        html = self.texto(self.cliente.get("/resumo"))
        self.assertIn("Convidados cadastrados: 4", html)
        self.assertIn("Atividades cadastradas: 5 (3 confirmadas, 0 lotadas)", html)
        self.assertIn("Inscrições registradas: 3", html)
        self.assertIn("Unidades de alimentos e bebidas: 190", html)

    def test_resumo_acompanha_novas_inscricoes(self):
        self.cliente.post("/inscricoes/nova", data={
            "convidado": next(i for i, n in _memoria.convidados.items() if n == "Diego Lima"),
            "atividade": next(iter(_memoria.atividades))})
        self.assertIn("Inscrições registradas: 4", self.texto(self.cliente.get("/resumo")))


class TestErrosInesperados(BaseWeb):
    def test_falha_inesperada_nao_expoe_detalhes(self):
        app = create_app(TesteConfig)
        app.config["PROPAGATE_EXCEPTIONS"] = False

        @app.get("/quebra")
        def quebra():
            raise RuntimeError("segredo-interno-123")

        with self.assertLogs(app.logger, level="ERROR"):
            resposta = app.test_client().get("/quebra")
        self.assertEqual(resposta.status_code, 500)
        self.assertIn("Ocorreu um erro inesperado.", resposta.get_data(as_text=True))
        self.assertNotIn("segredo-interno-123", resposta.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
