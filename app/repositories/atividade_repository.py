import sqlite3

from app.exceptions import DadoInvalidoError, RegistroDuplicadoError
from app.models.atividade import criar_atividade
from app.repositories._busca import nome_em_uso, padrao_like
from app.repositories.conexao import conexao

# O número de inscritos vem de um COUNT: nunca fica guardado em duplicidade.
SELECT_ATIVIDADE = (
    "SELECT a.*, (SELECT COUNT(*) FROM inscricoes i "
    "WHERE i.atividade_id = a.id) AS ocupadas FROM atividades a"
)


def atividade_da_linha(linha, prefixo=""):
    """Monta o objeto Atividade a partir de uma linha com as colunas da consulta."""
    return criar_atividade(
        linha[f"{prefixo}tipo"], linha[f"{prefixo}nome"], linha[f"{prefixo}horario"],
        linha[f"{prefixo}limite"], linha[f"{prefixo}status"],
        ocupadas=linha[f"{prefixo}ocupadas"], id=linha[f"{prefixo}id"],
    )


class AtividadeRepository:
    """CRUD de atividades (tabela ``atividades``)."""

    def __init__(self, caminho):
        self.__caminho = caminho

    def listar(self, busca=""):
        with conexao(self.__caminho) as con:
            linhas = con.execute(
                f"{SELECT_ATIVIDADE} WHERE cf(a.nome) LIKE ? ESCAPE '\\' "
                "ORDER BY a.horario, a.nome COLLATE NOCASE",
                (padrao_like(busca),),
            ).fetchall()
        return [atividade_da_linha(linha) for linha in linhas]

    def obter(self, atividade_id):
        with conexao(self.__caminho) as con:
            linha = con.execute(
                f"{SELECT_ATIVIDADE} WHERE a.id = ?", (atividade_id,)
            ).fetchone()
        return atividade_da_linha(linha) if linha else None

    @staticmethod
    def _garantir_nome_livre(con, nome, ignorar_id=None):
        if nome_em_uso(con, "atividades", nome, ignorar_id):
            raise RegistroDuplicadoError("Já existe uma atividade com este nome.")

    def criar(self, atividade):
        try:
            with conexao(self.__caminho) as con:
                self._garantir_nome_livre(con, atividade.nome)
                cursor = con.execute(
                    "INSERT INTO atividades (tipo, nome, horario, limite, status) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (atividade.tipo, atividade.nome, atividade.horario,
                     atividade.limite, atividade.status),
                )
                novo_id = cursor.lastrowid
        except sqlite3.IntegrityError:
            raise RegistroDuplicadoError(
                "Já existe uma atividade com este nome."
            ) from None
        return self.obter(novo_id)

    def atualizar(self, atividade_id, atividade):
        """Devolve True se a atividade existia."""
        try:
            with conexao(self.__caminho) as con:
                self._garantir_nome_livre(con, atividade.nome, atividade_id)
                cursor = con.execute(
                    "UPDATE atividades SET tipo = ?, nome = ?, horario = ?, "
                    "limite = ?, status = ? WHERE id = ?",
                    (atividade.tipo, atividade.nome, atividade.horario,
                     atividade.limite, atividade.status, atividade_id),
                )
        except sqlite3.IntegrityError as erro:
            if "limite" in str(erro):
                raise DadoInvalidoError(
                    "O limite não pode ser menor que o número de inscritos."
                ) from None
            raise RegistroDuplicadoError(
                "Já existe uma atividade com este nome."
            ) from None
        return cursor.rowcount > 0

    def excluir(self, atividade_id):
        try:
            with conexao(self.__caminho) as con:
                cursor = con.execute(
                    "DELETE FROM atividades WHERE id = ?", (atividade_id,)
                )
        except sqlite3.IntegrityError:
            raise DadoInvalidoError(
                "Cancele as inscrições desta atividade antes de excluí-la."
            ) from None
        return cursor.rowcount > 0
