"""Configurações gerais da aplicação.

Nenhuma senha ou segredo fica neste arquivo: valores sensíveis vêm de
variáveis de ambiente.
"""

import os
import secrets


class Config:
    # Chave usada pelo Flask para assinar a sessão (mensagens flash).
    # Defina LUAU_SECRET_KEY no ambiente para que ela sobreviva a reinícios;
    # sem ela, uma chave aleatória é gerada a cada execução.
    SECRET_KEY = os.environ.get("LUAU_SECRET_KEY") or secrets.token_hex(32)

    # --- Banco de dados (responsabilidade da Kauany) ---------------------
    # Quando o schema.sql e a conexão estiverem prontos, os parâmetros do
    # banco entram aqui (por exemplo, o caminho do arquivo SQLite).


class TesteConfig(Config):
    TESTING = True
    SECRET_KEY = "chave-somente-para-testes"
