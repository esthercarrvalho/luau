import sqlite3
from contextlib import closing

from app.database import get_connection
from app.models.atividade import AtividadeEsportiva, AtividadeRecreativa
from app.repositories.pessoa_repository import PessoaRepository
from excecoes import DadoInvalidoError, ParticipanteDuplicadoError

TIPOS = {
    "recreativa": AtividadeRecreativa,
    "esportiva": AtividadeEsportiva,
}


class AtividadeRepository:

    def __init__(self):
        self.__pessoas = PessoaRepository()

    def _tipo(self, atividade):
        if isinstance(atividade, AtividadeEsportiva):
            return "esportiva"
        if isinstance(atividade, AtividadeRecreativa):
            return "recreativa"
        raise DadoInvalidoError(
            "Só é possível salvar uma atividade esportiva ou recreativa."
        )

    def _para_objeto(self, conexao, linha):
        atividade = TIPOS[linha["tipo"]](linha["nome"], linha["vagas"])
        inscritos = conexao.execute(
            """
            SELECT p.* FROM inscricoes i
            JOIN pessoas p ON p.id = i.pessoa_id
            WHERE i.atividade_id = ?
            ORDER BY i.id
            """,
            (linha["id"],),
        ).fetchall()
        for pessoa in inscritos:
            atividade.adicionar_participante(
                self.__pessoas._para_objeto(pessoa)
            )
        return atividade

    # Criar
    def criar(self, atividade):
        tipo = self._tipo(atividade)
        if atividade.participantes:
            raise DadoInvalidoError(
                "Salve a atividade vazia e inscreva os convidados depois."
            )
        try:
            with closing(get_connection()) as conexao, conexao:
                conexao.execute(
                    "INSERT INTO atividades (tipo, nome, vagas) "
                    "VALUES (?, ?, ?)",
                    (tipo, atividade.nome, atividade.vagas),
                )
        except sqlite3.IntegrityError:
            raise DadoInvalidoError("Já existe uma atividade com este nome.")
        return atividade

    # Listar
    def listar(self):
        with closing(get_connection()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM atividades ORDER BY nome"
            ).fetchall()
            return [self._para_objeto(conexao, linha) for linha in linhas]

    # Buscar
    def buscar_por_nome(self, nome):
        with closing(get_connection()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM atividades WHERE nome LIKE ? ORDER BY nome",
                (f"%{nome}%",),
            ).fetchall()
            return [self._para_objeto(conexao, linha) for linha in linhas]

    def obter(self, nome):
        with closing(get_connection()) as conexao:
            linha = conexao.execute(
                "SELECT * FROM atividades WHERE nome = ?", (nome,)
            ).fetchone()
            return self._para_objeto(conexao, linha) if linha else None

    # Editar
    def editar(self, nome, novo_nome=None, vagas=None):
        atual = self.obter(nome)
        if atual is None:
            return None

        nova = type(atual)(
            novo_nome if novo_nome is not None else atual.nome,
            vagas if vagas is not None else atual.vagas,
        )
        for participante in atual.participantes:
            nova.adicionar_participante(participante)  # valida as vagas

        try:
            with closing(get_connection()) as conexao, conexao:
                conexao.execute(
                    "UPDATE atividades SET nome = ?, vagas = ? WHERE nome = ?",
                    (nova.nome, nova.vagas, nome),
                )
        except sqlite3.IntegrityError:
            raise DadoInvalidoError("Já existe uma atividade com este nome.")
        return nova

    # Excluir
    def excluir(self, nome):
        with closing(get_connection()) as conexao, conexao:
            cursor = conexao.execute(
                "DELETE FROM atividades WHERE nome = ?", (nome,)
            )
        return cursor.rowcount > 0

    # Inscrições
    def inscrever(self, nome_atividade, email_convidado):
        atividade = self.obter(nome_atividade)
        if atividade is None:
            raise DadoInvalidoError("Atividade não encontrada.")

        with closing(get_connection()) as conexao:
            pessoa = conexao.execute(
                "SELECT id FROM pessoas WHERE email = ? AND tipo = 'convidado'",
                (email_convidado,),
            ).fetchone()
        if pessoa is None:
            raise DadoInvalidoError("Convidado não encontrado.")

        convidado = self.__pessoas.buscar_por_email(email_convidado)
        atividade.adicionar_participante(convidado)  # lança erro se lotada

        try:
            with closing(get_connection()) as conexao, conexao:
                conexao.execute(
                    "INSERT INTO inscricoes (atividade_id, pessoa_id) "
                    "VALUES ((SELECT id FROM atividades WHERE nome = ?), ?)",
                    (nome_atividade, pessoa["id"]),
                )
        except sqlite3.IntegrityError:
            raise ParticipanteDuplicadoError(
                f"Convidado já inscrito em '{nome_atividade}'."
            )
        return atividade

    def desinscrever(self, nome_atividade, email_convidado):
        with closing(get_connection()) as conexao, conexao:
            cursor = conexao.execute(
                """
                DELETE FROM inscricoes
                WHERE atividade_id = (SELECT id FROM atividades WHERE nome = ?)
                  AND pessoa_id = (SELECT id FROM pessoas WHERE email = ?)
                """,
                (nome_atividade, email_convidado),
            )
        return cursor.rowcount > 0