from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.exceptions import (
    AtividadeLotadaError,
    DadoInvalidoError,
    ParticipanteDuplicadoError,
)
from app.routes._util import inteiro_opcional
from app.servicos import servicos

bp = Blueprint("inscricoes", __name__, url_prefix="/inscricoes")


def _formulario(convidado_id=None, atividade_id=None, status_http=200):
    return render_template(
        "inscricoes/form.html",
        convidados=servicos().pessoas.listar_convidados(),
        atividades=servicos().atividades.listar(),
        convidado_id=convidado_id, atividade_id=atividade_id,
    ), status_http


@bp.get("/")
def listar():
    busca = request.args.get("q", "").strip()
    atividade_id = inteiro_opcional(request.args.get("atividade"))
    return render_template(
        "inscricoes/lista.html",
        inscricoes=servicos().inscricoes.listar(busca, atividade_id),
        atividades=servicos().atividades.listar(),
        busca=busca, atividade_id=atividade_id,
    )


@bp.route("/nova", methods=["GET", "POST"])
def nova():
    if request.method == "GET":
        return _formulario(atividade_id=inteiro_opcional(request.args.get("atividade")))

    convidado_id = inteiro_opcional(request.form.get("convidado"))
    atividade_id = inteiro_opcional(request.form.get("atividade"))
    try:
        if convidado_id is None or atividade_id is None:
            raise DadoInvalidoError("Escolha o convidado e a atividade.")
        inscricao = servicos().inscricoes.inscrever(convidado_id, atividade_id)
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
    servicos().inscricoes.cancelar(inscricao_id)
    flash("Inscrição cancelada. A vaga foi liberada.", "sucesso")
    return redirect(url_for("inscricoes.listar"))
