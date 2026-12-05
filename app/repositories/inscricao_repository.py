import sqlite3

from app.exceptions import (
    AtividadeLotadaError,
    DadoInvalidoError,
    ParticipanteDuplicadoError,
)
from app.models.convidado import Convidado
from app.models.inscricao import Inscricao
from app.repositories._busca import padrao_like
from app.repositories.atividade_repository import atividade_da_linha
from app.repositories.conexao import conexao

# Junta inscrição + convidado + atividade (com o COUNT de ocupadas).
SELECT_INSCRICAO = """
    SELECT i.id AS inscricao_id, i.data AS inscricao_data,
           p.id AS p_id, p.nome AS p_nome, p.idade AS p_idade,
           p.telefone AS p_telefone, p.email AS p_email,
           p.confirmado AS p_confirmado,
           a.id AS a_id, a.tipo AS a_tipo, a.nome AS a_nome,
           a.horario AS a_horario, a.limite AS a_limite, a.status AS a_status,
           (SELECT COUNT(*) FROM inscricoes x WHERE x.atividade_id = a.id)
               AS a_ocupadas
      FROM inscricoes i
      JOIN pessoas p ON p.id = i.pessoa_id
      JOIN atividades a ON a.id = i.atividade_id
"""


def _para_objeto(linha):
    convidado = Convidado(
        linha["p_nome"], linha["p_idade"], linha["p_telefone"], linha["p_email"],
        confirmado=bool(linha["p_confirmado"]), id=linha["p_id"],
    )
    atividade = atividade_da_linha(linha, prefixo="a_")
    return Inscricao(convidado, atividade, id=linha["inscricao_id"],
                     data=linha["inscricao_data"])


class InscricaoRepository:
    """Leitura e gravação de inscrições (tabela ``inscricoes``)."""

    def __init__(self, caminho):
        self.__caminho = caminho

    def listar(self, busca="", atividade_id=None):
        with conexao(self.__caminho) as con:
            linhas = con.execute(
                f"{SELECT_INSCRICAO} "
                "WHERE (cf(p.nome) LIKE ? ESCAPE '\\' OR cf(a.nome) LIKE ? ESCAPE '\\') "
                "AND (? IS NULL OR a.id = ?) "
                "ORDER BY a.horario, a.nome COLLATE NOCASE, p.nome COLLATE NOCASE",
                (padrao_like(busca), padrao_like(busca), atividade_id, atividade_id),
            ).fetchall()
        return [_para_objeto(linha) for linha in linhas]

    def obter(self, inscricao_id):
        with conexao(self.__caminho) as con:
            linha = con.execute(
                f"{SELECT_INSCRICAO} WHERE i.id = ?", (inscricao_id,)
            ).fetchone()
        return _para_objeto(linha) if linha else None

    def buscar(self, convidado_id, atividade_id):
        with conexao(self.__caminho) as con:
            linha = con.execute(
                f"{SELECT_INSCRICAO} WHERE p.id = ? AND a.id = ?",
                (convidado_id, atividade_id),
            ).fetchone()
        return _para_objeto(linha) if linha else None

    def criar(self, inscricao):
        """Grava a inscrição. As regras do banco são a última defesa."""
        try:
            with conexao(self.__caminho) as con:
                cursor = con.execute(
                    "INSERT INTO inscricoes (pessoa_id, atividade_id) VALUES (?, ?)",
                    (inscricao.convidado_id, inscricao.atividade_id),
                )
                novo_id = cursor.lastrowid
        except sqlite3.IntegrityError as erro:
            mensagem = str(erro)
            if "UNIQUE" in mensagem:
                raise ParticipanteDuplicadoError(
                    f"{inscricao.convidado_nome} já está inscrito(a) "
                    f"em '{inscricao.atividade_nome}'."
                ) from None
            if "lotada" in mensagem:
                raise AtividadeLotadaError(
                    f"Sem vagas em '{inscricao.atividade_nome}'."
                ) from None
            raise DadoInvalidoError(
                "Não foi possível registrar a inscrição: confira o convidado "
                "e a atividade."
            ) from None
        return self.obter(novo_id)

    def excluir(self, inscricao_id):
        with conexao(self.__caminho) as con:
            cursor = con.execute(
                "DELETE FROM inscricoes WHERE id = ?", (inscricao_id,)
            )
        return cursor.rowcount > 0

    def contar(self):
        with conexao(self.__caminho) as con:
            return con.execute("SELECT COUNT(*) FROM inscricoes").fetchone()[0]
