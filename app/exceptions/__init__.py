"""Exceções personalizadas do sistema.

Por enquanto as classes da versão 1 continuam em ``excecoes.py`` (raiz do
repositório). Quando a Kauany mover esse arquivo para cá, as definições
substituem a importação abaixo e o restante do código não muda.
"""

from excecoes import (  # noqa: F401
    AtividadeLotadaError,
    DadoInvalidoError,
    EventoError,
    ParticipanteDuplicadoError,
    QuantidadeInvalidaError,
)


class RegistroNaoEncontradoError(EventoError):
    """Atividade, inscrição ou outro registro inexistente."""
