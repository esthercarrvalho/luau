"""Exceções personalizadas do Luau.

Todas herdam de ``EventoError``. As rotas capturam cada uma pelo nome; nunca
se usa ``except`` genérico. ``ErroDePersistenciaError`` é a única que carrega
uma falha técnica: o detalhe vai para o log e o usuário vê só uma mensagem
neutra.
"""


class EventoError(Exception):
    """Classe base de todos os erros do sistema."""


class DadoInvalidoError(EventoError):
    """Dado de entrada inválido (nome vazio, limite <= 0, e-mail inválido etc.)."""


class RegistroDuplicadoError(DadoInvalidoError):
    """Já existe um registro com o mesmo nome ou e-mail."""


class RegistroNaoEncontradoError(EventoError):
    """O registro pedido não existe no banco."""


class AtividadeLotadaError(EventoError):
    """Tentativa de inscrever alguém em atividade sem vagas."""


class ParticipanteDuplicadoError(EventoError):
    """Convidado já inscrito na atividade."""


class QuantidadeInvalidaError(EventoError):
    """Quantidade negativa ou estoque insuficiente."""


class ErroDePersistenciaError(EventoError):
    """Falha técnica ao acessar o banco (detalhes ficam só no log)."""
