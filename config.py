"""Configurações gerais da aplicação.

Nenhuma senha ou segredo fica neste arquivo: valores sensíveis vêm de
variáveis de ambiente.
"""

import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    # Chave usada pelo Flask para assinar a sessão (mensagens flash).
    # Defina LUAU_SECRET_KEY no ambiente para que ela sobreviva a reinícios;
    # sem ela, uma chave aleatória é gerada a cada execução.
    SECRET_KEY = os.environ.get("LUAU_SECRET_KEY") or secrets.token_hex(32)

    # Arquivo do banco SQLite. Pode ser trocado com LUAU_DATABASE.
    DATABASE = os.environ.get("LUAU_DATABASE") or str(BASE_DIR / "luau.db")


class TesteConfig(Config):
    TESTING = True
    SECRET_KEY = "chave-somente-para-testes"
