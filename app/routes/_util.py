"""Conversões de formulário usadas pelas rotas.

As rotas só adaptam os tipos (texto -> inteiro, caixa marcada -> booleano);
todas as regras de negócio ficam nos models e nos services.
"""

from flask import request

from app.exceptions import DadoInvalidoError


def inteiro(texto, mensagem, erro=DadoInvalidoError):
    try:
        return int((texto or "").strip())
    except ValueError:
        raise erro(mensagem) from None


def inteiro_opcional(valor):
    """Converte o parâmetro da URL para inteiro; vazio ou inválido vira None."""
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


def marcado(campo):
    """True se a caixa de seleção foi marcada no formulário."""
    return request.form.get(campo) == "on"
