
from flask import Flask

from config import Config
from app.repositories.conexao import inicializar_banco
from app.repositories.item_repository import ItemRepository
from app.services.item_service import ItemService
from app.routes import registrar_rotas


def create_app():
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static"
    )

    app.config.from_object(Config)

    caminho = app.config["DATABASE"]

    inicializar_banco(caminho)

    app.extensions["luau_itens"] = ItemService(
        ItemRepository(caminho)
    )

    registrar_rotas(app)

    return app
