"""PROVISÓRIO: service de itens (em memória).

Contrato que a Kauany deve manter ao trocar este arquivo pela versão real
(o resumo do luau depende apenas disto):

    contar_alimentos_e_bebidas()   -> int  (quantidade de itens cadastrados)
    contar_materiais()             -> int
    somar_unidades_alimentos_e_bebidas() -> int
    somar_unidades_materiais()     -> int
"""

from app.services import _memoria


def contar_alimentos_e_bebidas():
    return len(_memoria.itens)


def contar_materiais():
    return len(_memoria.materiais)


def somar_unidades_alimentos_e_bebidas():
    return sum(quantidade for _, quantidade, _ in _memoria.itens)


def somar_unidades_materiais():
    return sum(quantidade for _, quantidade, _ in _memoria.materiais)
