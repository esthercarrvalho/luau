from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.exceptions import (
    AtividadeLotadaError,
    DadoInvalidoError,
    ParticipanteDuplicadoError,
)
from app.services import atividade_service, inscricao_service, pessoa_service

bp = Blueprint("inscricoes", __name__, url_prefix="/inscricoes")


def _inteiro_opcional(valor):
    """Converte o parâmetro da URL para inteiro; vazio ou inválido vira None."""
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


def _formulario(convidado_id=None, atividade_id=None, status_http=200):
    return render_template(
        "inscricoes/form.html",
        convidados=pessoa_service.listar_convidados(),
        atividades=atividade_service.listar(),
        convidado_id=convidado_id, atividade_id=atividade_id,
    ), status_http


@bp.get("/")
def listar():
    busca = request.args.get("q", "").strip()
    atividade_id = _inteiro_opcional(request.args.get("atividade"))
    return render_template(
        "inscricoes/lista.html",
        inscricoes=inscricao_service.listar(busca, atividade_id),
        atividades=atividade_service.listar(),
        busca=busca, atividade_id=atividade_id,
    )


@bp.route("/nova", methods=["GET", "POST"])
def nova():
    if request.method == "GET":
        return _formulario(atividade_id=_inteiro_opcional(request.args.get("atividade")))

    convidado_id = _inteiro_opcional(request.form.get("convidado"))
    atividade_id = _inteiro_opcional(request.form.get("atividade"))
    try:
        if convidado_id is None or atividade_id is None:
            raise DadoInvalidoError("Escolha o convidado e a atividade.")
        inscricao = inscricao_service.inscrever(convidado_id, atividade_id)
    except (AtividadeLotadaError, ParticipanteDuplicadoError) as erro:
        flash(str(erro), "erro")
        return _formulario(convidado_id, atividade_id, status_http=409)
    except DadoInvalidoError as erro:
        flash(str(erro), "erro")
        return _formulario(convidado_id, atividade_id, status_http=400)

    flash(f"{inscricao.convidado_nome} foi inscrito(a) em '{inscricao.atividade_nome}'.",
          "sucesso")
    return redirect(url_for("inscricoes.listar"))


@bp.post("/<int:inscricao_id>/cancelar")
def cancelar(inscricao_id):
    inscricao_service.cancelar(inscricao_id)
    flash("Inscrição cancelada. A vaga foi liberada.", "sucesso")
    return redirect(url_for("inscricoes.listar"))
