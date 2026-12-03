from flask import Blueprint, render_template

from app.services import resumo_service

bp = Blueprint("main", __name__)

CARTOES_INICIO = (
    ("pessoas.convidados", "Convidados", "Gerencie os convidados do evento.", "coral", "♧"),
    ("pessoas.organizadores", "Organizadores", "Cadastre os responsáveis pelo luau.", "roxo", "♙"),
    ("atividades.listar", "Atividades", "Organize as atividades do evento.", "coral", "▦"),
    ("inscricoes.listar", "Inscrições", "Gerencie as inscrições nas atividades.", "dourado", "✎"),
    ("itens.alimentos_e_bebidas", "Alimentos e Bebidas", "Controle os alimentos e bebidas.", "verde", "♜"),
    ("itens.materiais", "Materiais", "Gerencie os materiais necessários.", "roxo", "⬡"),
    ("main.resumo", "Resumo", "Veja um panorama geral do seu luau.", "ciano", "▤"),
)


@bp.get("/")
def inicio():
    return render_template("index.html", cartoes=CARTOES_INICIO)


@bp.get("/resumo")
def resumo():
    return render_template("resumo.html", resumo=resumo_service.montar())
