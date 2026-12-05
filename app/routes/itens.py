"""Telas de alimentos, bebidas e materiais: listar (com filtro por categoria),
buscar, cadastrar, ver detalhes, editar, ajustar estoque e excluir.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.exceptions import (
    DadoInvalidoError,
    QuantidadeInvalidaError,
    RegistroDuplicadoError,
)
from app.routes._util import inteiro, marcado
from app.servicos import servicos

bp = Blueprint("itens", __name__, url_prefix="/itens")

# O que muda entre as duas áreas (comida e bebida / materiais).
GRUPOS = {
    "comida": {
        "titulo": "Alimentos e Bebidas",
        "descricao": "Controle os alimentos e bebidas do luau.",
        "categorias": ("Alimento", "Bebida"), "cor": "verde",
        "lista": "itens.alimentos_e_bebidas", "nova": "itens.novo_alimento_ou_bebida",
        "nova_label": "＋ Novo alimento ou bebida",
    },
    "material": {
        "titulo": "Materiais",
        "descricao": "Gerencie os materiais necessários para o evento.",
        "categorias": ("Material",), "cor": "roxo",
        "lista": "itens.materiais", "nova": "itens.novo_material",
        "nova_label": "＋ Novo material",
    },
}


def _grupo_da_categoria(categoria):
    return "material" if categoria == "Material" else "comida"


def _ler_formulario(categoria):
    """Valores como o usuário digitou. Só lê os campos da categoria escolhida."""
    dados = {"nome": request.form.get("nome", ""),
             "quantidade": request.form.get("quantidade", ""),
             "categoria": categoria}
    if categoria == "Alimento":
        dados["validade"] = request.form.get("validade", "")
        dados["vegetariano"] = marcado("vegetariano")
    elif categoria == "Bebida":
        dados["volume_ml"] = request.form.get("volume_ml", "")
        dados["alcoolica"] = marcado("alcoolica")
    else:
        dados["reutilizavel"] = marcado("reutilizavel")
    return dados


def _converter(bruto):
    """Texto -> número; as regras de negócio ficam nos models e no service."""
    convertido = dict(bruto)
    convertido.pop("categoria")
    convertido["quantidade"] = inteiro(
        bruto["quantidade"], "A quantidade deve ser um número inteiro.",
        erro=QuantidadeInvalidaError)
    if "volume_ml" in bruto:
        convertido["volume_ml"] = inteiro(
            bruto["volume_ml"], "O volume deve ser um número inteiro em ml.")
    if "validade" in bruto:
        convertido["validade"] = bruto["validade"].strip() or None
    return convertido


def _formulario(grupo, titulo, dados, item=None, status_http=200):
    info = GRUPOS[grupo]
    return render_template(
        "itens/form.html", grupo=info, titulo=titulo, dados=dados, item=item,
        categorias=info["categorias"],
        menu_ativo=info["lista"],
    ), status_http


def _dados_do_item(item):
    dados = {"nome": item.nome, "quantidade": str(item.quantidade),
             "categoria": item.categoria}
    if item.categoria == "Alimento":
        dados.update(validade=item.validade or "", vegetariano=item.vegetariano)
    elif item.categoria == "Bebida":
        dados.update(volume_ml=str(item.volume_ml), alcoolica=item.alcoolica)
    else:
        dados.update(reutilizavel=item.reutilizavel)
    return dados


def _listar(grupo):
    info = GRUPOS[grupo]
    busca = request.args.get("q", "").strip()
    categoria = request.args.get("categoria", "")
    categorias = (categoria,) if categoria in info["categorias"] else info["categorias"]
    itens = servicos().itens.listar(categorias, busca)
    return render_template(
        "itens/lista.html", grupo=info, itens=itens, busca=busca,
        categoria=categoria if categoria in info["categorias"] else "",
        menu_ativo=info["lista"],
    )


def _novo(grupo):
    info = GRUPOS[grupo]
    titulo = f"Novo item — {info['titulo']}"
    if request.method == "GET":
        categoria = request.args.get("categoria", info["categorias"][0])
        if categoria not in info["categorias"]:
            categoria = info["categorias"][0]
        vazio = {"nome": "", "quantidade": "1", "categoria": categoria,
                 "validade": "", "vegetariano": False,
                 "volume_ml": "500", "alcoolica": False, "reutilizavel": True}
        return _formulario(grupo, titulo, vazio)

    categoria = request.form.get("categoria", "")
    if categoria not in info["categorias"]:
        categoria = info["categorias"][0]
    bruto = _ler_formulario(categoria)
    try:
        item = servicos().itens.cadastrar(categoria, **_converter(bruto))
    except RegistroDuplicadoError as erro:
        flash(str(erro), "erro")
        return _formulario(grupo, titulo, bruto, status_http=409)
    except (DadoInvalidoError, QuantidadeInvalidaError) as erro:
        flash(str(erro), "erro")
        return _formulario(grupo, titulo, bruto, status_http=400)

    flash(f"{item.categoria} '{item.nome}' cadastrado.", "sucesso")
    return redirect(url_for(info["lista"]))


@bp.get("/alimentos-e-bebidas")
def alimentos_e_bebidas():
    return _listar("comida")


@bp.get("/materiais")
def materiais():
    return _listar("material")


@bp.route("/alimentos-e-bebidas/novo", methods=["GET", "POST"])
def novo_alimento_ou_bebida():
    return _novo("comida")


@bp.route("/materiais/novo", methods=["GET", "POST"])
def novo_material():
    return _novo("material")


@bp.get("/<int:item_id>")
def detalhe(item_id):
    item = servicos().itens.obter(item_id)
    info = GRUPOS[_grupo_da_categoria(item.categoria)]
    return render_template("itens/detalhe.html", item=item, grupo=info,
                           menu_ativo=info["lista"])


@bp.route("/<int:item_id>/editar", methods=["GET", "POST"])
def editar(item_id):
    item = servicos().itens.obter(item_id)
    grupo = _grupo_da_categoria(item.categoria)
    titulo = f"Editar {item.categoria.lower()}"

    if request.method == "GET":
        return _formulario(grupo, titulo, _dados_do_item(item), item)

    bruto = _ler_formulario(item.categoria)
    try:
        servicos().itens.atualizar(item_id, **_converter(bruto))
    except RegistroDuplicadoError as erro:
        flash(str(erro), "erro")
        return _formulario(grupo, titulo, bruto, item, 409)
    except (DadoInvalidoError, QuantidadeInvalidaError) as erro:
        flash(str(erro), "erro")
        return _formulario(grupo, titulo, bruto, item, 400)

    flash("Item atualizado.", "sucesso")
    return redirect(url_for("itens.detalhe", item_id=item_id))


@bp.post("/<int:item_id>/estoque")
def estoque(item_id):
    try:
        quantidade = inteiro(
            request.form.get("quantidade", ""),
            "A quantidade deve ser um número inteiro.",
            erro=QuantidadeInvalidaError)
        item = servicos().itens.ajustar_estoque(
            item_id, request.form.get("operacao", ""), quantidade)
    except (DadoInvalidoError, QuantidadeInvalidaError) as erro:
        flash(str(erro), "erro")
    else:
        flash(f"Estoque de '{item.nome}' atualizado: {item.quantidade} unidade(s).",
              "sucesso")
    return redirect(url_for("itens.detalhe", item_id=item_id))


@bp.post("/<int:item_id>/excluir")
def excluir(item_id):
    item = servicos().itens.obter(item_id)
    servicos().itens.excluir(item_id)
    flash(f"{item.categoria} '{item.nome}' excluído.", "sucesso")
    return redirect(url_for(GRUPOS[_grupo_da_categoria(item.categoria)]["lista"]))
