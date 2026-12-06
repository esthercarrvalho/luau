"""Service do resumo do luau: só combina os números dos outros services."""

from dataclasses import dataclass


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


class ResumoService:
    def __init__(self, pessoas, atividades, inscricoes, itens):
        self.__pessoas = pessoas
        self.__atividades = atividades
        self.__inscricoes = inscricoes
        self.__itens = itens

    def montar(self):
        atividades = self.__atividades.listar()
        return Resumo(
            convidados=self.__pessoas.contar_convidados(),
            organizadores=self.__pessoas.contar_organizadores(),
            atividades=len(atividades),
            atividades_confirmadas=sum(1 for a in atividades if a.status == "Confirmada"),
            atividades_lotadas=sum(1 for a in atividades if a.lotada),
            inscricoes=self.__inscricoes.contar(),
            alimentos_e_bebidas=self.__itens.contar_alimentos_e_bebidas(),
            unidades_alimentos_e_bebidas=self.__itens.somar_unidades_alimentos_e_bebidas(),
            materiais=self.__itens.contar_materiais(),
            unidades_materiais=self.__itens.somar_unidades_materiais(),
        )
