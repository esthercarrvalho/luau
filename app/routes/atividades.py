from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.exceptions import DadoInvalidoError
from app.services import atividade_service

bp = Blueprint("atividades", __name__, url_prefix="/atividades")

CAMPOS = ("nome", "horario", "limite", "status", "tipo")


def _ler_formulario():
    """Valores como o usuário digitou (usados para repreencher o formulário)."""
    return {campo: request.form.get(campo, "") for campo in CAMPOS}


def _converter(bruto):
    """Adapta o tipo do limite (texto -> inteiro); as regras ficam no service."""
    try:
        limite = int(bruto["limite"])
    except ValueError:
        raise DadoInvalidoError(
            "O limite de participantes deve ser um número inteiro."
        ) from None
    return {**bruto, "limite": limite}


def _formulario(titulo, dados, atividade=None, status_http=200):
    return render_template(
        "atividades/form.html", titulo=titulo, dados=dados, atividade=atividade,
        status_validos=atividade_service.STATUS_VALIDOS,
        tipos_validos=atividade_service.TIPOS_VALIDOS,
    ), status_http


@bp.get("/")
def listar():
    busca = request.args.get("q", "").strip()
    return render_template(
        "atividades/lista.html",
        atividades=atividade_service.listar(busca), busca=busca,
    )


@bp.route("/nova", methods=["GET", "POST"])
def nova():
    if request.method == "GET":
        return _formulario("Nova atividade", {
            "nome": "", "horario": "15:00", "limite": "20",
            "status": "Pendente", "tipo": "Recreativa",
        })

    bruto = _ler_formulario()
    try:
        atividade = atividade_service.cadastrar(**_converter(bruto))
    except DadoInvalidoError as erro:
        flash(str(erro), "erro")
        return _formulario("Nova atividade", bruto, status_http=400)

    flash(f"Atividade '{atividade.nome}' cadastrada.", "sucesso")
    return redirect(url_for("atividades.listar"))


@bp.route("/<int:atividade_id>/editar", methods=["GET", "POST"])
def editar(atividade_id):
    atividade = atividade_service.obter(atividade_id)

    if request.method == "GET":
        return _formulario("Editar atividade", {
            "nome": atividade.nome, "horario": atividade.horario,
            "limite": str(atividade.limite), "status": atividade.status,
            "tipo": atividade.tipo,
        }, atividade)

    bruto = _ler_formulario()
    try:
        atividade_service.atualizar(atividade_id, **_converter(bruto))
    except DadoInvalidoError as erro:
        flash(str(erro), "erro")
        return _formulario("Editar atividade", bruto, atividade, 400)

    flash("Atividade atualizada.", "sucesso")
    return redirect(url_for("atividades.listar"))


@bp.post("/<int:atividade_id>/excluir")
def excluir(atividade_id):
    atividade = atividade_service.obter(atividade_id)
    try:
        atividade_service.excluir(atividade_id)
    except DadoInvalidoError as erro:
        flash(str(erro), "erro")
    else:
        flash(f"Atividade '{atividade.nome}' excluída.", "sucesso")
    return redirect(url_for("atividades.listar"))
