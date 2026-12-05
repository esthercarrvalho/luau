"""Tratamento central de erros: converte exceções em páginas compreensíveis.

Aqui só entram exceções específicas. Nenhum ``except`` genérico: falhas
inesperadas caem no handler 500, que registra o problema no log e mostra uma
mensagem neutra, sem detalhes técnicos.
"""

from flask import render_template
from werkzeug.exceptions import InternalServerError, NotFound

from app.exceptions import (
    ErroDePersistenciaError,
    EventoError,
    RegistroNaoEncontradoError,
)


def registrar_erros(app):

    @app.errorhandler(RegistroNaoEncontradoError)
    def registro_nao_encontrado(erro):
        return render_template("erro.html", titulo="Não encontrado",
                               mensagem=str(erro)), 404

    @app.errorhandler(ErroDePersistenciaError)
    def falha_no_banco(erro):
        # O detalhe técnico já foi registrado no log por repositories/conexao.py.
        return render_template("erro.html", titulo="Banco de dados indisponível",
                               mensagem=str(erro)), 500

    @app.errorhandler(EventoError)
    def erro_de_dominio(erro):
        # Rede de segurança: as rotas tratam cada exceção do domínio no
        # próprio formulário; o que escapar chega aqui.
        return render_template("erro.html", titulo="Não foi possível concluir",
                               mensagem=str(erro)), 400

    @app.errorhandler(NotFound)
    def pagina_inexistente(erro):
        return render_template("erro.html", titulo="Página não encontrada",
                               mensagem="O endereço que você abriu não existe."), 404

    @app.errorhandler(InternalServerError)
    def erro_interno(erro):
        # O Flask já registra o traceback no log antes de chegar aqui.
        return render_template(
            "erro.html", titulo="Algo deu errado",
            mensagem="Ocorreu um erro inesperado. Tente novamente em instantes.",
        ), 500
