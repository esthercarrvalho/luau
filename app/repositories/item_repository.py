import sqlite3

from app.exceptions import RegistroDuplicadoError
from app.models.alimento import Alimento
from app.models.bebida import Bebida
from app.models.material import Material
from app.repositories._busca import nome_em_uso, padrao_like
from app.repositories.conexao import conexao


class ItemRepository:
    """CRUD de alimentos, bebidas e materiais (tabela ``itens``)."""

    def __init__(self, caminho):
        self.__caminho = caminho

    @staticmethod
    def _para_objeto(linha):
        categoria = linha["categoria"]
        if categoria == "Alimento":
            return Alimento(linha["nome"], linha["quantidade"], linha["validade"],
                            bool(linha["vegetariano"]), id=linha["id"])
        if categoria == "Bebida":
            volume = linha["volume_ml"]
            volume = int(volume) if float(volume).is_integer() else volume
            return Bebida(linha["nome"], linha["quantidade"], volume,
                          bool(linha["alcoolica"]), id=linha["id"])
        return Material(linha["nome"], linha["quantidade"],
                        bool(linha["reutilizavel"]), id=linha["id"])

    @staticmethod
    def _valores(item):
        """(validade, vegetariano, volume_ml, alcoolica, reutilizavel) do item."""
        if isinstance(item, Alimento):
            return item.validade, int(item.vegetariano), None, None, None
        if isinstance(item, Bebida):
            return None, None, item.volume_ml, int(item.alcoolica), None
        return None, None, None, None, int(item.reutilizavel)

    @staticmethod
    def _garantir_nome_livre(con, nome, ignorar_id=None):
        if nome_em_uso(con, "itens", nome, ignorar_id):
            raise RegistroDuplicadoError(f"Já existe um item chamado '{nome}'.")

    def criar(self, item):
        try:
            with conexao(self.__caminho) as con:
                self._garantir_nome_livre(con, item.nome)
                cursor = con.execute(
                    "INSERT INTO itens (categoria, nome, quantidade, validade, "
                    "vegetariano, volume_ml, alcoolica, reutilizavel) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (item.categoria, item.nome, item.quantidade,
                     *self._valores(item)),
                )
                novo_id = cursor.lastrowid
        except sqlite3.IntegrityError:
            raise RegistroDuplicadoError(
                f"Já existe um item chamado '{item.nome}'."
            ) from None
        return self.obter(novo_id)

    def listar(self, categorias=(), busca=""):
        categorias = tuple(categorias)
        filtro = ""
        parametros = [padrao_like(busca)]
        if categorias:
            filtro = f" AND categoria IN ({', '.join('?' * len(categorias))})"
            parametros.extend(categorias)
        with conexao(self.__caminho) as con:
            linhas = con.execute(
                "SELECT * FROM itens WHERE cf(nome) LIKE ? ESCAPE '\\'"
                f"{filtro} ORDER BY nome COLLATE NOCASE",
                parametros,
            ).fetchall()
        return [self._para_objeto(linha) for linha in linhas]

    def obter(self, item_id):
        with conexao(self.__caminho) as con:
            linha = con.execute(
                "SELECT * FROM itens WHERE id = ?", (item_id,)
            ).fetchone()
        return self._para_objeto(linha) if linha else None

    def atualizar(self, item_id, item):
        """Grava os campos do objeto na linha ``item_id``. Devolve True se existia."""
        try:
            with conexao(self.__caminho) as con:
                self._garantir_nome_livre(con, item.nome, item_id)
                cursor = con.execute(
                    "UPDATE itens SET nome = ?, quantidade = ?, validade = ?, "
                    "vegetariano = ?, volume_ml = ?, alcoolica = ?, "
                    "reutilizavel = ? WHERE id = ? AND categoria = ?",
                    (item.nome, item.quantidade, *self._valores(item),
                     item_id, item.categoria),
                )
        except sqlite3.IntegrityError:
            raise RegistroDuplicadoError(
                f"Já existe um item chamado '{item.nome}'."
            ) from None
        return cursor.rowcount > 0

    def excluir(self, item_id):
        with conexao(self.__caminho) as con:
            cursor = con.execute("DELETE FROM itens WHERE id = ?", (item_id,))
        return cursor.rowcount > 0

    def contar(self, categorias):
        categorias = tuple(categorias)
        with conexao(self.__caminho) as con:
            return con.execute(
                "SELECT COUNT(*) FROM itens WHERE categoria IN "
                f"({', '.join('?' * len(categorias))})", categorias,
            ).fetchone()[0]

    def somar_unidades(self, categorias):
        categorias = tuple(categorias)
        with conexao(self.__caminho) as con:
            return con.execute(
                "SELECT COALESCE(SUM(quantidade), 0) FROM itens WHERE categoria IN "
                f"({', '.join('?' * len(categorias))})", categorias,
            ).fetchone()[0]
