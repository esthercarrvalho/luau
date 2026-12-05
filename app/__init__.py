"""Fábrica da aplicação Flask."""

from datetime import date

from flask import Flask

from config import Config


def create_app(config_class=Config, database=None):
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )
    app.config.from_object(config_class)
    if database is not None:
        app.config["DATABASE"] = str(database)

    from app.errors import registrar_erros
    from app.repositories.conexao import inicializar_banco
    from app.routes import registrar_rotas
    from app.servicos import criar_servicos

    inicializar_banco(app.config["DATABASE"])
    app.extensions["luau"] = criar_servicos(app.config["DATABASE"])

    @app.template_filter("data_br")
    def data_br(valor):
        """AAAA-MM-DD -> DD/MM/AAAA (vazio se não houver data)."""
        return date.fromisoformat(valor).strftime("%d/%m/%Y") if valor else ""

    registrar_rotas(app)
    registrar_erros(app)
    return app
