"""PROVISÓRIO: service de inscrições (em memória).

Contrato que a Kauany deve manter ao trocar este arquivo pela versão real:

    listar(busca="", atividade_id=None) -> lista de Inscricao
    inscrever(convidado_id, atividade_id) -> Inscricao
        levanta AtividadeLotadaError, ParticipanteDuplicadoError,
        DadoInvalidoError ou RegistroNaoEncontradoError
    cancelar(inscricao_id)              -> None (a vaga volta a ficar livre)
    contar()                            -> int

Cada Inscricao devolvida precisa ter: id, convidado_id, convidado_nome,
atividade_id e atividade_nome.
"""

from dataclasses import dataclass

from app.exceptions import (
    AtividadeLotadaError,
    DadoInvalidoError,
    ParticipanteDuplicadoError,
    RegistroNaoEncontradoError,
)
from app.services import _memoria, atividade_service


@dataclass(frozen=True)
class Inscricao:
    id: int
    convidado_id: int
    convidado_nome: str
    atividade_id: int
    atividade_nome: str


def _montar(inscricao_id):
    dados = _memoria.inscricoes[inscricao_id]
    return Inscricao(
        id=inscricao_id,
        convidado_id=dados["convidado_id"],
        convidado_nome=_memoria.convidados[dados["convidado_id"]],
        atividade_id=dados["atividade_id"],
        atividade_nome=_memoria.atividades[dados["atividade_id"]]["nome"],
    )


def listar(busca="", atividade_id=None):
    busca = (busca or "").strip().lower()
    resultado = []
    for inscricao_id, dados in _memoria.inscricoes.items():
        if atividade_id is not None and dados["atividade_id"] != atividade_id:
            continue
        inscricao = _montar(inscricao_id)
        if busca in inscricao.convidado_nome.lower() or busca in inscricao.atividade_nome.lower():
            resultado.append(inscricao)
    return resultado


def inscrever(convidado_id, atividade_id):
    if convidado_id not in _memoria.convidados:
        raise DadoInvalidoError("Escolha um convidado válido.")
    atividade = atividade_service.obter(atividade_id)

    for dados in _memoria.inscricoes.values():
        if (dados["convidado_id"] == convidado_id
                and dados["atividade_id"] == atividade_id):
            raise ParticipanteDuplicadoError(
                f"{_memoria.convidados[convidado_id]} já está inscrito(a) "
                f"em '{atividade.nome}'."
            )
    if atividade.lotada:
        raise AtividadeLotadaError(f"Sem vagas em '{atividade.nome}'.")

    novo_id = _memoria.proximo_id()
    _memoria.inscricoes[novo_id] = {
        "convidado_id": convidado_id, "atividade_id": atividade_id,
    }
    return _montar(novo_id)


def cancelar(inscricao_id):
    if inscricao_id not in _memoria.inscricoes:
        raise RegistroNaoEncontradoError("Inscrição não encontrada.")
    del _memoria.inscricoes[inscricao_id]


def contar():
    return len(_memoria.inscricoes)
