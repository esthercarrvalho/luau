"""PROVISÓRIO: service de pessoas (em memória).

Contrato que a Camyla deve manter ao trocar este arquivo pela versão real
(as telas de inscrição e o resumo dependem apenas disto):

    listar_convidados()      -> lista de objetos com id e nome
    contar_convidados()      -> int
    contar_organizadores()   -> int
"""

from dataclasses import dataclass

from app.services import _memoria


@dataclass(frozen=True)
class ConvidadoResumo:
    id: int
    nome: str


def listar_convidados():
    return sorted(
        (ConvidadoResumo(i, n) for i, n in _memoria.convidados.items()),
        key=lambda c: c.nome.lower(),
    )


def contar_convidados():
    return len(_memoria.convidados)


def contar_organizadores():
    return len(_memoria.organizadores)
