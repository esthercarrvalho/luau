"""Telas de convidados e organizadores: listar, buscar, cadastrar, editar e excluir.

As duas telas têm o mesmo fluxo; ``TIPOS`` descreve o que muda entre elas e
``_registrar`` cria as rotas de cada uma.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.exceptions import DadoInvalidoError, RegistroDuplicadoError
from app.routes._util import inteiro, marcado
from app.servicos import servicos

bp = Blueprint("pessoas", __name__, url_prefix="/pessoas")

TIPOS = {
    "convidado": {
        "rota": "convidados", "plural": "Convidados", "singular": "convidado",
        "descricao": "Gerencie as pessoas convidadas para o luau.",
        "cor": "coral", "nova_label": "＋ Novo convidado",
        "lista": "pessoas.convidados", "nova": "pessoas.novo_convidado",
        "editar": "pessoas.editar_convidado", "excluir": "pessoas.excluir_convidado",
    },
    "organizador": {
        "rota": "organizadores", "plural": "Organizadores", "singular": "organizador",
        "descricao": "Cadastre quem organiza o luau.",
        "cor": "roxo", "nova_label": "＋ Novo organizador",
        "lista": "pessoas.organizadores", "nova": "pessoas.novo_organizador",
        "editar": "pessoas.editar_organizador", "excluir": "pessoas.excluir_organizador",
    },
}


def _ler_formulario(chave):
    dados = {campo: request.form.get(campo, "")
             for campo in ("nome", "idade", "telefone", "email")}
    if chave == "convidado":
        dados["confirmado"] = marcado("confirmado")
    else:
        dados["funcao"] = request.form.get("funcao", "")
    return dados


def _converter(bruto):
    idade = inteiro(bruto["idade"], "A idade deve ser um número inteiro válido.")
    return {**bruto, "idade": idade}


def _formulario(chave, titulo, dados, pessoa=None, status_http=200):
    return render_template(
        "pessoas/form.html", tipo=TIPOS[chave], chave=chave, titulo=titulo,
        dados=dados, pessoa=pessoa,
    ), status_http


def _dados_da_pessoa(chave, pessoa):
    dados = {"nome": pessoa.nome, "idade": str(pessoa.idade),
             "telefone": pessoa.telefone, "email": pessoa.email}
    if chave == "convidado":
        dados["confirmado"] = pessoa.confirmado
    else:
        dados["funcao"] = pessoa.funcao
    return dados


def _registrar(chave):
    tipo = TIPOS[chave]
    pessoas = lambda: servicos().pessoas  # noqa: E731 (atalho local)

    def listar():
        busca = request.args.get("q", "").strip()
        encontradas = (pessoas().listar_convidados(busca) if chave == "convidado"
                       else pessoas().listar_organizadores(busca))
        return render_template("pessoas/lista.html", tipo=tipo, chave=chave,
                               pessoas=encontradas, busca=busca)

    def nova():
        titulo = f"Novo {tipo['singular']}"
        if request.method == "GET":
            vazio = {"nome": "", "idade": "", "telefone": "", "email": ""}
            vazio.update({"confirmado": False} if chave == "convidado"
                         else {"funcao": ""})
            return _formulario(chave, titulo, vazio)

        bruto = _ler_formulario(chave)
        cadastrar = (pessoas().cadastrar_convidado if chave == "convidado"
                     else pessoas().cadastrar_organizador)
        try:
            pessoa = cadastrar(**_converter(bruto))
        except RegistroDuplicadoError as erro:
            flash(str(erro), "erro")
            return _formulario(chave, titulo, bruto, status_http=409)
        except DadoInvalidoError as erro:
            flash(str(erro), "erro")
            return _formulario(chave, titulo, bruto, status_http=400)

        flash(f"{tipo['singular'].capitalize()} '{pessoa.nome}' cadastrado(a).",
              "sucesso")
        return redirect(url_for(tipo["lista"]))

    def editar(pessoa_id):
        titulo = f"Editar {tipo['singular']}"
        pessoa = (pessoas().obter_convidado(pessoa_id) if chave == "convidado"
                  else pessoas().obter_organizador(pessoa_id))
        if request.method == "GET":
            return _formulario(chave, titulo, _dados_da_pessoa(chave, pessoa), pessoa)

        bruto = _ler_formulario(chave)
        atualizar = (pessoas().atualizar_convidado if chave == "convidado"
                     else pessoas().atualizar_organizador)
        try:
            atualizar(pessoa_id, **_converter(bruto))
        except RegistroDuplicadoError as erro:
            flash(str(erro), "erro")
            return _formulario(chave, titulo, bruto, pessoa, 409)
        except DadoInvalidoError as erro:
            flash(str(erro), "erro")
            return _formulario(chave, titulo, bruto, pessoa, 400)

        flash("Dados atualizados.", "sucesso")
        return redirect(url_for(tipo["lista"]))

    def excluir(pessoa_id):
        if chave == "convidado":
            pessoa = pessoas().obter_convidado(pessoa_id)
            pessoas().excluir_convidado(pessoa_id)
        else:
            pessoa = pessoas().obter_organizador(pessoa_id)
            pessoas().excluir_organizador(pessoa_id)
        flash(f"{tipo['singular'].capitalize()} '{pessoa.nome}' excluído(a).",
              "sucesso")
        return redirect(url_for(tipo["lista"]))

    base = f"/{tipo['rota']}"
    bp.add_url_rule(f"{base}", endpoint=tipo["lista"].split(".")[1],
                    view_func=listar)
    bp.add_url_rule(f"{base}/novo", endpoint=tipo["nova"].split(".")[1],
                    view_func=nova, methods=["GET", "POST"])
    bp.add_url_rule(f"{base}/<int:pessoa_id>/editar",
                    endpoint=tipo["editar"].split(".")[1],
                    view_func=editar, methods=["GET", "POST"])
    bp.add_url_rule(f"{base}/<int:pessoa_id>/excluir",
                    endpoint=tipo["excluir"].split(".")[1],
                    view_func=excluir, methods=["POST"])


for _chave in TIPOS:
    _registrar(_chave)
