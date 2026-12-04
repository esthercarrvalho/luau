import sqlite3
from contextlib import closing

from app.database import get_connection
from app.models.convidado import Convidado
from app.models.organizador import Organizador
from excecoes import DadoInvalidoError


class PessoaRepository:

    def _para_objeto(self, linha):
        if linha["tipo"] == "organizador":
            return Organizador(
                linha["nome"], linha["idade"], linha["telefone"],
                linha["email"], linha["funcao"],
            )
        convidado = Convidado(
            linha["nome"], linha["idade"], linha["telefone"], linha["email"],
        )
        if linha["confirmado"]:
            convidado.confirmar_presenca()
        return convidado

    # Criar
    def criar(self, pessoa):
        if isinstance(pessoa, Organizador):
            tipo, funcao = "organizador", pessoa.funcao
        elif isinstance(pessoa, Convidado):
            tipo, funcao = "convidado", None
        else:
            raise DadoInvalidoError(
                "Só é possível salvar um Convidado ou um Organizador."
            )

        try:
            with closing(get_connection()) as conexao, conexao:
                conexao.execute(
                    """
                    INSERT INTO pessoas
                        (tipo, nome, idade, telefone, email, funcao, confirmado)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        tipo, pessoa.nome, pessoa.idade, pessoa.telefone,
                        pessoa.email, funcao,
                        int(getattr(pessoa, "confirmado", False)),
                    ),
                )
        except sqlite3.IntegrityError:
            raise DadoInvalidoError("Já existe uma pessoa com este e-mail.")
        return pessoa

    # Listar
    def listar(self):
        with closing(get_connection()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM pessoas ORDER BY nome"
            ).fetchall()
        return [self._para_objeto(linha) for linha in linhas]

    # Buscar
    def buscar_por_nome(self, nome):
        with closing(get_connection()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM pessoas WHERE nome LIKE ? ORDER BY nome",
                (f"%{nome}%",),
            ).fetchall()
        return [self._para_objeto(linha) for linha in linhas]

    def buscar_por_email(self, email):
        with closing(get_connection()) as conexao:
            linha = conexao.execute(
                "SELECT * FROM pessoas WHERE email = ?", (email,)
            ).fetchone()
        return self._para_objeto(linha) if linha else None

    # Editar
    def editar(self, email, nome=None, idade=None,
               telefone=None, novo_email=None):
        pessoa = self.buscar_por_email(email)
        if pessoa is None:
            return None

        pessoa.atualizar_dados(
            nome=nome, idade=idade, telefone=telefone, email=novo_email
        )

        try:
            with closing(get_connection()) as conexao, conexao:
                conexao.execute(
                    """
                    UPDATE pessoas
                    SET nome = ?, idade = ?, telefone = ?, email = ?
                    WHERE email = ?
                    """,
                    (pessoa.nome, pessoa.idade, pessoa.telefone,
                     pessoa.email, email),
                )
        except sqlite3.IntegrityError:
            raise DadoInvalidoError("Já existe uma pessoa com este e-mail.")
        return pessoa

    def atualizar_confirmacao(self, email, confirmado):
        with closing(get_connection()) as conexao, conexao:
            cursor = conexao.execute(
                "UPDATE pessoas SET confirmado = ? "
                "WHERE email = ? AND tipo = 'convidado'",
                (int(confirmado), email),
            )
        return cursor.rowcount > 0

    # Excluir
    def excluir(self, email):
        with closing(get_connection()) as conexao, conexao:
            cursor = conexao.execute(
                "DELETE FROM pessoas WHERE email = ?", (email,)
            )
        return cursor.rowcount > 0