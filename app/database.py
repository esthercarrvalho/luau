import sqlite3
from contextlib import closing
from pathlib import Path

CAMINHO_BANCO = Path(__file__).resolve().parent.parent / "luau.db"


def get_connection():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def criar_tabelas():
    with closing(get_connection()) as conexao, conexao:
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS pessoas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL CHECK (tipo IN ('convidado', 'organizador')),
                nome TEXT NOT NULL,
                idade INTEGER NOT NULL,
                telefone TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                funcao TEXT,
                confirmado INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS atividades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL CHECK (tipo IN ('recreativa', 'esportiva')),
                nome TEXT NOT NULL UNIQUE,
                vagas INTEGER NOT NULL CHECK (vagas > 0)
            )
            """
        )
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS inscricoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                atividade_id INTEGER NOT NULL
                    REFERENCES atividades(id) ON DELETE CASCADE,
                pessoa_id INTEGER NOT NULL
                    REFERENCES pessoas(id) ON DELETE CASCADE,
                UNIQUE (atividade_id, pessoa_id)
            )
            """
        )