"""Conexão com o SQLite e criação do esquema.

Único módulo que abre conexões. Falhas técnicas do banco são registradas no
log e convertidas em ``ErroDePersistenciaError``, com mensagem neutra para o
usuário. ``sqlite3.IntegrityError`` (violação de regra) sobe como está para
cada repository traduzir em uma exceção de domínio.
"""

import logging
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from app.exceptions import ErroDePersistenciaError

logger = logging.getLogger(__name__)

SCHEMA = Path(__file__).resolve().parents[2] / "schema.sql"


def _abrir(caminho):
    conexao = sqlite3.connect(caminho)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    # O LIKE do SQLite só ignora maiúsculas ASCII; cf() faz buscas como
    # "água" encontrarem "Água".
    conexao.create_function("cf", 1, lambda texto: texto.casefold() if texto else texto,
                            deterministic=True)
    return conexao


@contextmanager
def conexao(caminho):
    """Abre uma conexão, confirma (commit) no fim e desfaz (rollback) se falhar."""
    aberta = None
    try:
        aberta = _abrir(caminho)
        with aberta:
            yield aberta
    except sqlite3.IntegrityError:
        raise
    except sqlite3.Error as erro:
        logger.exception("Falha ao acessar o banco de dados")
        raise ErroDePersistenciaError(
            "Não foi possível acessar o banco de dados. Tente novamente."
        ) from erro
    finally:
        if aberta is not None:
            aberta.close()


def inicializar_banco(caminho):
    """Cria as tabelas que ainda não existem (não apaga dados)."""
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    script = SCHEMA.read_text(encoding="utf-8")
    with conexao(caminho) as con:
        con.executescript(script)


def violacao(erro):
    """Nome da restrição violada, por exemplo 'SQLITE_CONSTRAINT_UNIQUE'."""
    return getattr(erro, "sqlite_errorname", "") or ""
