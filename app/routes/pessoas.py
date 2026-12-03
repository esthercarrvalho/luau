"""Telas de convidados e organizadores.

PLACEHOLDER: estas rotas só existem para o menu funcionar. A Julie substitui
este arquivo pelas telas reais (listar, buscar, cadastrar, editar, excluir).
"""

from flask import Blueprint, render_template

bp = Blueprint("pessoas", __name__, url_prefix="/pessoas")


@bp.get("/convidados")
def convidados():
    return render_template("em_construcao.html", titulo="Convidados")


@bp.get("/organizadores")
def organizadores():
    return render_template("em_construcao.html", titulo="Organizadores")
