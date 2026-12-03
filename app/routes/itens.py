"""Telas de alimentos, bebidas e materiais.

PLACEHOLDER: estas rotas só existem para o menu funcionar. A Julie substitui
este arquivo pelas telas reais (filtro por categoria e detalhes do item).
"""

from flask import Blueprint, render_template

bp = Blueprint("itens", __name__, url_prefix="/itens")


@bp.get("/alimentos-e-bebidas")
def alimentos_e_bebidas():
    return render_template("em_construcao.html", titulo="Alimentos e Bebidas")


@bp.get("/materiais")
def materiais():
    return render_template("em_construcao.html", titulo="Materiais")
