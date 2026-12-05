"""Fluxos principais pela interface web (base: Esther; telas de pessoas e itens: Julie).

Rodar com:  python -m unittest discover -s tests -t .
Cada teste usa um banco SQLite temporário, já com os dados de exemplo.
"""

import unittest

from app import create_app
from config import TesteConfig
from tests.base import BaseWeb


class TestNavegacao(BaseWeb):
    def test_paginas_principais_abrem(self):
        for caminho in ("/", "/atividades/", "/atividades/nova", "/inscricoes/",
                        "/inscricoes/nova", "/resumo", "/pessoas/convidados",
                        "/pessoas/convidados/novo", "/pessoas/organizadores",
                        "/pessoas/organizadores/novo", "/itens/alimentos-e-bebidas",
                        "/itens/alimentos-e-bebidas/novo", "/itens/materiais",
                        "/itens/materiais/novo"):
            with self.subTest(caminho=caminho):
                self.assertEqual(self.cliente.get(caminho).status_code, 200)

    def test_menu_aparece_com_item_ativo(self):
        html = self.texto(self.cliente.get("/atividades/"))
        self.assertIn('aria-label="Menu principal"', html)
        self.assertIn('aria-current="page"', html)

    def test_item_do_menu_fica_ativo_nas_telas_de_pessoas_e_itens(self):
        html = self.texto(self.cliente.get("/pessoas/organizadores/novo"))
        self.assertEqual(html.count('aria-current="page"'), 1)
        detalhe = self.texto(self.cliente.get(f"/itens/{self.item('Mesas').id}"))
        self.assertEqual(detalhe.count('aria-current="page"'), 1)

    def test_pagina_inexistente_mostra_mensagem_amigavel(self):
        resposta = self.cliente.get("/nao-existe")
        self.assertEqual(resposta.status_code, 404)
        self.assertIn("Página não encontrada", self.texto(resposta))

    def test_paginas_carregam_css_e_js_globais(self):
        html = self.texto(self.cliente.get("/"))
        self.assertIn("css/global.css", html)
        self.assertIn("js/global.js", html)
        self.assertEqual(self.cliente.get("/static/js/global.js").status_code, 200)
        self.assertEqual(self.cliente.get("/static/css/global.css").status_code, 200)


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
        antes = len(self.servicos.atividades.listar())
        resposta = self.cliente.post("/atividades/nova", data=self.dados(nome="  "))
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("O nome da atividade não pode ser vazio.", self.texto(resposta))
        self.assertEqual(len(self.servicos.atividades.listar()), antes)

    def test_nome_repetido_mostra_erro(self):
        resposta = self.cliente.post("/atividades/nova", data=self.dados(nome="karaokê"))
        self.assertEqual(resposta.status_code, 409)
        self.assertIn("Já existe uma atividade com este nome.", self.texto(resposta))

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
        atividade = self.atividade("Karaokê")
        resposta = self.cliente.post(
            f"/atividades/{atividade.id}/editar",
            data=self.dados(nome="Karaokê Noturno", limite="40"),
            follow_redirects=True)
        self.assertIn("Atividade atualizada.", self.texto(resposta))
        self.assertIn("Karaokê Noturno", self.texto(resposta))

    def test_limite_menor_que_inscritos_e_rejeitado(self):
        atividade = self.atividade("Vôlei de Praia")   # tem 1 inscrito
        self.cliente.post("/inscricoes/nova", data={
            "convidado": self.convidado("Diego Lima").id, "atividade": atividade.id})
        resposta = self.cliente.post(
            f"/atividades/{atividade.id}/editar",
            data=self.dados(nome="Vôlei de Praia", limite="1"))
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("menor que o número de inscritos", self.texto(resposta))

    def test_excluir_atividade_sem_inscritos(self):
        atividade = self.atividade("Futebol de Areia")
        resposta = self.cliente.post(f"/atividades/{atividade.id}/excluir",
                                     follow_redirects=True)
        self.assertIn("excluída", self.texto(resposta))
        self.assertNotIn("Futebol de Areia", [a.nome for a in self.servicos.atividades.listar()])

    def test_excluir_atividade_com_inscritos_mostra_erro(self):
        atividade = self.atividade("Vôlei de Praia")
        resposta = self.cliente.post(f"/atividades/{atividade.id}/excluir",
                                     follow_redirects=True)
        self.assertIn("Cancele as inscrições", self.texto(resposta))
        self.assertIn("Vôlei de Praia", [a.nome for a in self.servicos.atividades.listar()])

    def test_atividade_inexistente_retorna_404_com_mensagem(self):
        resposta = self.cliente.get("/atividades/9999/editar")
        self.assertEqual(resposta.status_code, 404)
        self.assertIn("Atividade não encontrada.", self.texto(resposta))


class TestInscricoes(BaseWeb):
    def inscrever(self, convidado, atividade, **extra):
        return self.cliente.post("/inscricoes/nova", data={
            "convidado": self.convidado(convidado).id,
            "atividade": self.atividade(atividade).id}, **extra)

    def test_inscrever_convidado(self):
        resposta = self.inscrever("Diego Lima", "Karaokê", follow_redirects=True)
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Diego Lima foi inscrito(a) em", self.texto(resposta))

    def test_inscricao_duplicada_mostra_mensagem(self):
        resposta = self.inscrever("Ana Silva", "Vôlei de Praia")   # já inscrita
        self.assertEqual(resposta.status_code, 409)
        self.assertIn("já está inscrito(a)", self.texto(resposta))

    def test_atividade_lotada_mostra_mensagem(self):
        atividade = self.atividade("Karaokê")
        self.servicos.atividades.atualizar(
            atividade.id, "Karaokê", "20:00", 1, "Pendente", "Recreativa")
        self.inscrever("Ana Silva", "Karaokê")
        resposta = self.inscrever("Bruno Santos", "Karaokê")
        self.assertEqual(resposta.status_code, 409)
        self.assertIn("Sem vagas em", self.texto(resposta))
        self.assertIn("Lotada", self.texto(self.cliente.get("/atividades/")))

    def test_cancelar_libera_a_vaga(self):
        atividade = self.atividade("Karaokê")
        self.servicos.atividades.atualizar(
            atividade.id, "Karaokê", "20:00", 1, "Pendente", "Recreativa")
        self.inscrever("Ana Silva", "Karaokê")
        inscricao = next(i for i in self.servicos.inscricoes.listar()
                         if i.atividade_id == atividade.id)

        resposta = self.cliente.post(f"/inscricoes/{inscricao.id}/cancelar",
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
        atividade = self.atividade("Caça ao Tesouro")
        html = self.texto(self.cliente.get(f"/inscricoes/?atividade={atividade.id}"))
        self.assertIn("Bruno Santos", html)
        self.assertNotIn("Carla Souza", html)

    def test_cancelar_inscricao_inexistente_retorna_404(self):
        resposta = self.cliente.post("/inscricoes/9999/cancelar")
        self.assertEqual(resposta.status_code, 404)
        self.assertIn("Inscrição não encontrada.", self.texto(resposta))

    def test_botoes_de_cancelar_pedem_confirmacao(self):
        self.assertIn("data-confirmar", self.texto(self.cliente.get("/inscricoes/")))


class TestPessoas(BaseWeb):
    def dados_convidado(self, **extra):
        base = {"nome": "Fernanda Lima", "idade": "27", "telefone": "84 98888-0000",
                "email": "fer@email.com", "confirmado": "on"}
        return {**base, **extra}

    def dados_organizador(self, **extra):
        base = {"nome": "Marina", "idade": "30", "telefone": "84 97777-0000",
                "email": "marina@email.com", "funcao": "Música"}
        return {**base, **extra}

    def test_listar_e_buscar_convidados(self):
        html = self.texto(self.cliente.get("/pessoas/convidados"))
        self.assertIn("Ana Silva", html)
        self.assertNotIn("Esther", html)
        busca = self.texto(self.cliente.get("/pessoas/convidados?q=bruno"))
        self.assertIn("Bruno Santos", busca)
        self.assertNotIn("Ana Silva", busca)

    def test_busca_sem_resultado(self):
        html = self.texto(self.cliente.get("/pessoas/convidados?q=zzz"))
        self.assertIn("encontrado(a) para", html)

    def test_cadastrar_convidado(self):
        resposta = self.cliente.post("/pessoas/convidados/novo",
                                     data=self.dados_convidado(), follow_redirects=True)
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Fernanda Lima", self.texto(resposta))
        self.assertTrue(self.convidado("Fernanda Lima").confirmado)

    def test_cadastrar_convidado_nao_confirmado(self):
        dados = self.dados_convidado()
        del dados["confirmado"]
        self.cliente.post("/pessoas/convidados/novo", data=dados)
        self.assertFalse(self.convidado("Fernanda Lima").confirmado)

    def test_dados_invalidos_de_convidado(self):
        casos = (({"nome": "  "}, "O campo nome é obrigatório."),
                 ({"idade": "abc"}, "número inteiro válido"),
                 ({"idade": "-4"}, "entre 0 e 130"),
                 ({"email": "sem-arroba"}, "E-mail inválido."),
                 ({"telefone": ""}, "O campo telefone é obrigatório."))
        for extra, mensagem in casos:
            with self.subTest(extra=extra):
                antes = self.servicos.pessoas.contar_convidados()
                resposta = self.cliente.post("/pessoas/convidados/novo",
                                             data=self.dados_convidado(**extra))
                self.assertEqual(resposta.status_code, 400)
                self.assertIn(mensagem, self.texto(resposta))
                self.assertEqual(self.servicos.pessoas.contar_convidados(), antes)

    def test_email_repetido_mostra_erro(self):
        resposta = self.cliente.post("/pessoas/convidados/novo",
                                     data=self.dados_convidado(email="ANA@email.com"))
        self.assertEqual(resposta.status_code, 409)
        self.assertIn("Já existe uma pessoa com este e-mail.", self.texto(resposta))

    def test_formulario_mantem_dados_apos_erro(self):
        html = self.texto(self.cliente.post(
            "/pessoas/convidados/novo", data=self.dados_convidado(idade="abc")))
        self.assertIn('value="Fernanda Lima"', html)
        self.assertIn("checked", html)

    def test_editar_convidado(self):
        ana = self.convidado("Ana Silva")
        resposta = self.cliente.post(
            f"/pessoas/convidados/{ana.id}/editar",
            data=self.dados_convidado(nome="Ana Souza", email="ana@email.com"),
            follow_redirects=True)
        self.assertIn("Dados atualizados.", self.texto(resposta))
        self.assertEqual(self.servicos.pessoas.obter_convidado(ana.id).nome, "Ana Souza")

    def test_tela_de_edicao_vem_preenchida(self):
        ana = self.convidado("Ana Silva")
        html = self.texto(self.cliente.get(f"/pessoas/convidados/{ana.id}/editar"))
        self.assertIn('value="Ana Silva"', html)
        self.assertIn('value="ana@email.com"', html)

    def test_excluir_convidado_remove_inscricoes(self):
        ana = self.convidado("Ana Silva")
        resposta = self.cliente.post(f"/pessoas/convidados/{ana.id}/excluir",
                                     follow_redirects=True)
        self.assertIn("excluído(a)", self.texto(resposta))
        self.assertEqual(self.servicos.inscricoes.contar(), 2)
        self.assertEqual(self.atividade("Vôlei de Praia").ocupadas, 0)

    def test_organizadores_cadastrar_editar_excluir(self):
        resposta = self.cliente.post("/pessoas/organizadores/novo",
                                     data=self.dados_organizador(), follow_redirects=True)
        self.assertIn("Marina", self.texto(resposta))
        marina = next(o for o in self.servicos.pessoas.listar_organizadores()
                      if o.nome == "Marina")
        self.cliente.post(f"/pessoas/organizadores/{marina.id}/editar",
                          data=self.dados_organizador(funcao="Cozinha"))
        self.assertEqual(self.servicos.pessoas.obter_organizador(marina.id).funcao, "Cozinha")
        self.cliente.post(f"/pessoas/organizadores/{marina.id}/excluir")
        self.assertEqual(self.servicos.pessoas.contar_organizadores(), 1)

    def test_organizador_exige_funcao(self):
        resposta = self.cliente.post("/pessoas/organizadores/novo",
                                     data=self.dados_organizador(funcao=" "))
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("função do organizador é obrigatória", self.texto(resposta))

    def test_pessoa_do_outro_tipo_ou_inexistente_retorna_404(self):
        esther = self.servicos.pessoas.listar_organizadores()[0]
        for caminho in (f"/pessoas/convidados/{esther.id}/editar",
                        "/pessoas/organizadores/9999/editar"):
            with self.subTest(caminho=caminho):
                self.assertEqual(self.cliente.get(caminho).status_code, 404)
        resposta = self.cliente.post("/pessoas/convidados/9999/excluir")
        self.assertEqual(resposta.status_code, 404)
        self.assertIn("Convidado não encontrado.", self.texto(resposta))

    def test_exclusao_pede_confirmacao(self):
        self.assertIn("data-confirmar", self.texto(self.cliente.get("/pessoas/convidados")))
        self.assertIn("data-confirmar", self.texto(self.cliente.get("/pessoas/organizadores")))


class TestItens(BaseWeb):
    def dados_alimento(self, **extra):
        base = {"categoria": "Alimento", "nome": "Pizza", "quantidade": "12",
                "validade": "2026-12-31", "vegetariano": "on"}
        return {**base, **extra}

    def dados_bebida(self, **extra):
        base = {"categoria": "Bebida", "nome": "Suco de uva", "quantidade": "24",
                "volume_ml": "300"}
        return {**base, **extra}

    def dados_material(self, **extra):
        base = {"categoria": "Material", "nome": "Toalhas", "quantidade": "15",
                "reutilizavel": "on"}
        return {**base, **extra}

    def test_listar_alimentos_e_bebidas_e_materiais(self):
        comida = self.texto(self.cliente.get("/itens/alimentos-e-bebidas"))
        self.assertIn("Hambúrguer", comida)
        self.assertIn("Refrigerante", comida)
        self.assertNotIn("Mesas", comida)
        self.assertIn("Mesas", self.texto(self.cliente.get("/itens/materiais")))

    def test_filtro_por_categoria(self):
        alimentos = self.texto(self.cliente.get("/itens/alimentos-e-bebidas?categoria=Alimento"))
        self.assertIn("Hambúrguer", alimentos)
        self.assertNotIn("Refrigerante", alimentos)
        bebidas = self.texto(self.cliente.get("/itens/alimentos-e-bebidas?categoria=Bebida"))
        self.assertIn("Refrigerante", bebidas)
        self.assertNotIn("Hambúrguer", bebidas)

    def test_categoria_desconhecida_mostra_todos(self):
        html = self.texto(self.cliente.get("/itens/alimentos-e-bebidas?categoria=Outra"))
        self.assertIn("Hambúrguer", html)
        self.assertIn("Refrigerante", html)

    def test_buscar_por_nome(self):
        html = self.texto(self.cliente.get("/itens/alimentos-e-bebidas?q=água"))
        self.assertIn("Água", html)
        self.assertNotIn("Hambúrguer", html)

    def test_busca_sem_resultado(self):
        html = self.texto(self.cliente.get("/itens/materiais?q=zzz"))
        self.assertIn("Nenhum item encontrado", html)

    def test_cadastrar_cada_categoria(self):
        casos = (("/itens/alimentos-e-bebidas/novo", self.dados_alimento(), "Pizza"),
                 ("/itens/alimentos-e-bebidas/novo", self.dados_bebida(), "Suco de uva"),
                 ("/itens/materiais/novo", self.dados_material(), "Toalhas"))
        for caminho, dados, nome in casos:
            with self.subTest(nome=nome):
                resposta = self.cliente.post(caminho, data=dados, follow_redirects=True)
                self.assertEqual(resposta.status_code, 200)
                self.assertIn(nome, self.texto(resposta))
                self.assertEqual(self.item(nome).categoria, dados["categoria"])
        self.assertTrue(self.item("Pizza").vegetariano)
        self.assertEqual(self.item("Suco de uva").volume_ml, 300)
        self.assertFalse(self.item("Suco de uva").alcoolica)

    def test_dados_invalidos_de_item(self):
        casos = (("/itens/alimentos-e-bebidas/novo", self.dados_alimento(nome=" "),
                  "O nome do item não pode ser vazio."),
                 ("/itens/alimentos-e-bebidas/novo", self.dados_alimento(quantidade="-1"),
                  "maior ou igual a zero"),
                 ("/itens/alimentos-e-bebidas/novo", self.dados_alimento(quantidade="x"),
                  "número inteiro"),
                 ("/itens/alimentos-e-bebidas/novo", self.dados_alimento(validade="31/12/2026"),
                  "validade deve ser uma data"),
                 ("/itens/alimentos-e-bebidas/novo", self.dados_bebida(volume_ml="0"),
                  "volume da bebida"),
                 ("/itens/alimentos-e-bebidas/novo", self.dados_bebida(volume_ml="abc"),
                  "volume deve ser um número"))
        for caminho, dados, mensagem in casos:
            with self.subTest(mensagem=mensagem):
                antes = len(self.servicos.itens.listar())
                resposta = self.cliente.post(caminho, data=dados)
                self.assertEqual(resposta.status_code, 400)
                self.assertIn(mensagem, self.texto(resposta))
                self.assertEqual(len(self.servicos.itens.listar()), antes)

    def test_nome_de_item_repetido(self):
        resposta = self.cliente.post("/itens/materiais/novo",
                                     data=self.dados_material(nome="MESAS"))
        self.assertEqual(resposta.status_code, 409)
        self.assertIn("Já existe um item chamado", self.texto(resposta))

    def test_categoria_fora_do_grupo_e_ignorada(self):
        # Um material não pode ser criado pela tela de comida: cai na 1ª categoria do grupo.
        self.cliente.post("/itens/alimentos-e-bebidas/novo",
                          data=self.dados_material(nome="Intruso", categoria="Material"))
        self.assertEqual(self.item("Intruso").categoria, "Alimento")

    def test_detalhes_do_item(self):
        refri = self.item("Refrigerante")
        html = self.texto(self.cliente.get(f"/itens/{refri.id}"))
        self.assertIn("Volume de cada unidade", html)
        self.assertIn("350 ml", html)
        self.assertIn("[Bebida]", html)
        material = self.texto(self.cliente.get(f"/itens/{self.item('Mesas').id}"))
        self.assertIn("Reutilizável", material)

    def test_editar_item(self):
        refri = self.item("Refrigerante")
        resposta = self.cliente.post(
            f"/itens/{refri.id}/editar",
            data=self.dados_bebida(nome="Refrigerante Zero", quantidade="40",
                                   volume_ml="600", alcoolica="on"),
            follow_redirects=True)
        self.assertIn("Item atualizado.", self.texto(resposta))
        novo = self.servicos.itens.obter(refri.id)
        self.assertEqual((novo.nome, novo.quantidade, novo.volume_ml, novo.alcoolica),
                         ("Refrigerante Zero", 40, 600, True))

    def test_editar_nao_muda_a_categoria(self):
        refri = self.item("Refrigerante")
        self.cliente.post(f"/itens/{refri.id}/editar",
                          data=self.dados_alimento(nome="Refrigerante"))
        self.assertEqual(self.servicos.itens.obter(refri.id).categoria, "Bebida")

    def test_tela_de_edicao_vem_preenchida(self):
        html = self.texto(self.cliente.get(f"/itens/{self.item('Refrigerante').id}/editar"))
        self.assertIn('value="Refrigerante"', html)
        self.assertIn('value="350"', html)

    def test_ajustar_estoque(self):
        mesas = self.item("Mesas")
        resposta = self.cliente.post(f"/itens/{mesas.id}/estoque",
                                     data={"operacao": "adicionar", "quantidade": "5"},
                                     follow_redirects=True)
        self.assertIn("Estoque de &#39;Mesas&#39; atualizado: 15", self.texto(resposta))
        self.cliente.post(f"/itens/{mesas.id}/estoque",
                          data={"operacao": "retirar", "quantidade": "3"})
        self.assertEqual(self.servicos.itens.obter(mesas.id).quantidade, 12)

    def test_estoque_insuficiente_mostra_erro(self):
        mesas = self.item("Mesas")
        resposta = self.cliente.post(f"/itens/{mesas.id}/estoque",
                                     data={"operacao": "retirar", "quantidade": "999"},
                                     follow_redirects=True)
        self.assertIn("Estoque insuficiente de", self.texto(resposta))
        self.assertEqual(self.servicos.itens.obter(mesas.id).quantidade, 10)

    def test_estoque_com_quantidade_invalida(self):
        mesas = self.item("Mesas")
        for dados in ({"operacao": "adicionar", "quantidade": "x"},
                      {"operacao": "adicionar", "quantidade": "-2"},
                      {"operacao": "dobrar", "quantidade": "1"}):
            with self.subTest(dados=dados):
                self.cliente.post(f"/itens/{mesas.id}/estoque", data=dados)
                self.assertEqual(self.servicos.itens.obter(mesas.id).quantidade, 10)

    def test_excluir_item_volta_para_a_lista_do_grupo(self):
        mesas = self.item("Mesas")
        resposta = self.cliente.post(f"/itens/{mesas.id}/excluir")
        self.assertEqual(resposta.status_code, 302)
        self.assertTrue(resposta.headers["Location"].endswith("/itens/materiais"))
        self.assertNotIn("Mesas", [i.nome for i in self.servicos.itens.listar()])

    def test_item_inexistente_retorna_404(self):
        for caminho in ("/itens/9999", "/itens/9999/editar"):
            with self.subTest(caminho=caminho):
                resposta = self.cliente.get(caminho)
                self.assertEqual(resposta.status_code, 404)
                self.assertIn("Item não encontrado.", self.texto(resposta))

    def test_exclusao_pede_confirmacao(self):
        self.assertIn("data-confirmar", self.texto(self.cliente.get("/itens/materiais")))


class TestResumo(BaseWeb):
    def test_resumo_mostra_os_totais(self):
        html = self.texto(self.cliente.get("/resumo"))
        self.assertIn("Convidados cadastrados: 4", html)
        self.assertIn("Organizadores cadastrados: 1", html)
        self.assertIn("Atividades cadastradas: 5 (3 confirmadas, 0 lotadas)", html)
        self.assertIn("Inscrições registradas: 3", html)
        self.assertIn("Unidades de alimentos e bebidas: 190", html)
        self.assertIn("Unidades de materiais: 266", html)

    def test_resumo_acompanha_novas_inscricoes(self):
        self.cliente.post("/inscricoes/nova", data={
            "convidado": self.convidado("Diego Lima").id,
            "atividade": self.atividade("Karaokê").id})
        self.assertIn("Inscrições registradas: 4", self.texto(self.cliente.get("/resumo")))


class TestErrosInesperados(BaseWeb):
    def test_falha_inesperada_nao_expoe_detalhes(self):
        app = create_app(TesteConfig, database=self.caminho)
        app.config["PROPAGATE_EXCEPTIONS"] = False

        @app.get("/quebra")
        def quebra():
            raise RuntimeError("segredo-interno-123")

        with self.assertLogs(app.logger, level="ERROR"):
            resposta = app.test_client().get("/quebra")
        self.assertEqual(resposta.status_code, 500)
        self.assertIn("Ocorreu um erro inesperado.", resposta.get_data(as_text=True))
        self.assertNotIn("segredo-interno-123", resposta.get_data(as_text=True))

    def test_falha_do_banco_mostra_mensagem_neutra(self):
        import os
        app = create_app(TesteConfig, database=self.caminho)
        app.config["PROPAGATE_EXCEPTIONS"] = False
        os.remove(self.caminho)
        os.mkdir(self.caminho)       # o caminho do banco agora é uma pasta: o acesso falha
        with self.assertLogs("app.repositories.conexao", level="ERROR"):
            resposta = app.test_client().get("/pessoas/convidados")
        self.assertEqual(resposta.status_code, 500)
        html = resposta.get_data(as_text=True)
        self.assertIn("Não foi possível acessar o banco de dados", html)
        self.assertNotIn("unable to open", html)
        os.rmdir(self.caminho)


if __name__ == "__main__":
    unittest.main()
