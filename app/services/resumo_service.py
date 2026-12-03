"""Service do resumo do luau.

Este arquivo é definitivo: ele só combina os números dos outros services e
não conhece o banco nem a memória provisória.
"""

from dataclasses import dataclass

from app.services import (
    atividade_service,
    inscricao_service,
    item_service,
    pessoa_service,
)


@dataclass(frozen=True)
class Resumo:
    convidados: int
    organizadores: int
    atividades: int
    atividades_confirmadas: int
    atividades_lotadas: int
    inscricoes: int
    alimentos_e_bebidas: int
    unidades_alimentos_e_bebidas: int
    materiais: int
    unidades_materiais: int


def montar():
    atividades = atividade_service.listar()
    return Resumo(
        convidados=pessoa_service.contar_convidados(),
        organizadores=pessoa_service.contar_organizadores(),
        atividades=len(atividades),
        atividades_confirmadas=sum(1 for a in atividades if a.status == "Confirmada"),
        atividades_lotadas=sum(1 for a in atividades if a.lotada),
        inscricoes=inscricao_service.contar(),
        alimentos_e_bebidas=item_service.contar_alimentos_e_bebidas(),
        unidades_alimentos_e_bebidas=item_service.somar_unidades_alimentos_e_bebidas(),
        materiais=item_service.contar_materiais(),
        unidades_materiais=item_service.somar_unidades_materiais(),
    )
