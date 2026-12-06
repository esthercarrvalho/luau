import sqlite3

from app.exceptions import RegistroDuplicadoError
from app.models.convidado import Convidado
from app.models.organizador import Organizador
from app.repositories._busca import padrao_like
from app.repositories.conexao import conexao


class PessoaRepository:
    """CRUD de convidados e organizadores (tabela ``pessoas``)."""

    TIPOS = ("convidado", "organizador")

    def __init__(self, caminho):
        self.__caminho = caminho

    @staticmethod
    def _para_objeto(linha):
        if linha["tipo"] == "organizador":
            return Organizador(
                linha["nome"], linha["idade"], linha["telefone"],
                linha["email"], linha["funcao"], id=linha["id"],
            )
        return Convidado(
            linha["nome"], linha["idade"], linha["telefone"], linha["email"],
            confirmado=bool(linha["confirmado"]), id=linha["id"],
        )

    @staticmethod
    def _valores(pessoa):
        if isinstance(pessoa, Organizador):
            return "organizador", pessoa.funcao, 0
        return "convidado", None, int(pessoa.confirmado)

    def criar(self, pessoa):
        tipo, funcao, confirmado = self._valores(pessoa)
        try:
            with conexao(self.__caminho) as con:
                cursor = con.execute(
                    "INSERT INTO pessoas "
                    "(tipo, nome, idade, telefone, email, funcao, confirmado) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (tipo, pessoa.nome, pessoa.idade, pessoa.telefone,
                     pessoa.email, funcao, confirmado),
                )
                novo_id = cursor.lastrowid
        except sqlite3.IntegrityError:
            raise RegistroDuplicadoError("Já existe uma pessoa com este e-mail.") from None
        return self.obter(novo_id)

    def listar(self, tipo, busca=""):
        with conexao(self.__caminho) as con:
            linhas = con.execute(
                "SELECT * FROM pessoas WHERE tipo = ? "
                "AND (cf(nome) LIKE ? ESCAPE '\\' OR cf(email) LIKE ? ESCAPE '\\') "
                "ORDER BY nome COLLATE NOCASE, id",
                (tipo, padrao_like(busca), padrao_like(busca)),
            ).fetchall()
        return [self._para_objeto(linha) for linha in linhas]

    def obter(self, pessoa_id, tipo=None):
        with conexao(self.__caminho) as con:
            linha = con.execute(
                "SELECT * FROM pessoas WHERE id = ? AND (? IS NULL OR tipo = ?)",
                (pessoa_id, tipo, tipo),
            ).fetchone()
        return self._para_objeto(linha) if linha else None

    def buscar_por_email(self, email):
        with conexao(self.__caminho) as con:
            linha = con.execute(
                "SELECT * FROM pessoas WHERE email = ?", (email,)
            ).fetchone()
        return self._para_objeto(linha) if linha else None

    def atualizar(self, pessoa_id, pessoa):
        """Grava os campos do objeto na linha ``pessoa_id``. Devolve True se existia."""
        tipo, funcao, confirmado = self._valores(pessoa)
        try:
            with conexao(self.__caminho) as con:
                cursor = con.execute(
                    "UPDATE pessoas SET nome = ?, idade = ?, telefone = ?, "
                    "email = ?, funcao = ?, confirmado = ? "
                    "WHERE id = ? AND tipo = ?",
                    (pessoa.nome, pessoa.idade, pessoa.telefone, pessoa.email,
                     funcao, confirmado, pessoa_id, tipo),
                )
        except sqlite3.IntegrityError:
            raise RegistroDuplicadoError("Já existe uma pessoa com este e-mail.") from None
        return cursor.rowcount > 0

    def excluir(self, pessoa_id):
        with conexao(self.__caminho) as con:
            cursor = con.execute("DELETE FROM pessoas WHERE id = ?", (pessoa_id,))
        return cursor.rowcount > 0

    def contar(self, tipo):
        with conexao(self.__caminho) as con:
            return con.execute(
                "SELECT COUNT(*) FROM pessoas WHERE tipo = ?", (tipo,)
            ).fetchone()[0]
