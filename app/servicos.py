"""Monta os services com seus repositories e os entrega às rotas.

É o único lugar que conhece todas as camadas ao mesmo tempo (composição).
"""

from dataclasses import dataclass

from flask import current_app

from app.repositories.atividade_repository import AtividadeRepository
from app.repositories.inscricao_repository import InscricaoRepository
from app.repositories.item_repository import ItemRepository
from app.repositories.pessoa_repository import PessoaRepository
from app.services.atividade_service import AtividadeService
from app.services.inscricao_service import InscricaoService
from app.services.item_service import ItemService
from app.services.pessoa_service import PessoaService
from app.services.resumo_service import ResumoService


@dataclass(frozen=True)
class Servicos:
    pessoas: PessoaService
    atividades: AtividadeService
    inscricoes: InscricaoService
    itens: ItemService
    resumo: ResumoService


def criar_servicos(caminho_banco):
    pessoas_repo = PessoaRepository(caminho_banco)
    atividades_repo = AtividadeRepository(caminho_banco)
    inscricoes_repo = InscricaoRepository(caminho_banco)
    itens_repo = ItemRepository(caminho_banco)

    pessoas = PessoaService(pessoas_repo)
    atividades = AtividadeService(atividades_repo)
    inscricoes = InscricaoService(inscricoes_repo, atividades_repo, pessoas_repo)
    itens = ItemService(itens_repo)
    resumo = ResumoService(pessoas, atividades, inscricoes, itens)
    return Servicos(pessoas, atividades, inscricoes, itens, resumo)


def servicos():
    """Services da aplicação atual (usado dentro das rotas)."""
    return current_app.extensions["luau"]
