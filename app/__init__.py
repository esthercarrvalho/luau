"""Fábrica da aplicação Flask."""

from flask import Flask

from config import Config


def create_app(config_class=Config):
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )
    app.config.from_object(config_class)

    from app.errors import registrar_erros
    from app.routes import registrar_rotas

    registrar_rotas(app)
    registrar_erros(app)
    return app
