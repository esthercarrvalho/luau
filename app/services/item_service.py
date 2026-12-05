from app.exceptions import (
    DadoInvalidoError,
    QuantidadeInvalidaError,
    RegistroNaoEncontradoError,
)
from app.models.alimento import Alimento
from app.models.bebida import Bebida
from app.models.material import Material

CLASSES = {"Alimento": Alimento, "Bebida": Bebida, "Material": Material}
# Campos específicos de cada categoria, além de nome e quantidade.
CAMPOS_EXTRAS = {
    "Alimento": {"validade", "vegetariano"},
    "Bebida": {"volume_ml", "alcoolica"},
    "Material": {"reutilizavel"},
}
COMIDA_E_BEBIDA = ("Alimento", "Bebida")
MATERIAIS = ("Material",)


class ItemService:
    """Casos de uso de alimentos, bebidas e materiais."""

    CATEGORIAS = tuple(CLASSES)

    def __init__(self, repositorio):
        self.__repo = repositorio

    def listar(self, categorias=(), busca=""):
        return self.__repo.listar(categorias, busca)

    def obter(self, item_id):
        item = self.__repo.obter(item_id)
        if item is None:
            raise RegistroNaoEncontradoError("Item não encontrado.")
        return item

    def cadastrar(self, categoria, nome, quantidade, **extras):
        """``extras`` depende da categoria (validade/vegetariano, volume_ml/alcoolica
        ou reutilizavel)."""
        classe = CLASSES.get(categoria)
        if classe is None:
            raise DadoInvalidoError("Escolha uma categoria válida para o item.")
        self.__conferir_extras(categoria, extras)
        return self.__repo.criar(classe(nome, quantidade, **extras))

    def atualizar(self, item_id, nome, quantidade, **extras):
        item = self.obter(item_id)
        self.__conferir_extras(item.categoria, extras)
        item.atualizar_dados(nome, quantidade, **extras)
        self.__repo.atualizar(item_id, item)
        return self.obter(item_id)

    def ajustar_estoque(self, item_id, operacao, quantidade):
        """``operacao`` é 'adicionar' ou 'retirar' (RN07 e RN08)."""
        item = self.obter(item_id)
        if operacao == "adicionar":
            item.adicionar(quantidade)
        elif operacao == "retirar":
            item.retirar(quantidade)
        else:
            raise DadoInvalidoError("Escolha adicionar ou retirar.")
        self.__repo.atualizar(item_id, item)
        return self.obter(item_id)

    def excluir(self, item_id):
        self.obter(item_id)
        self.__repo.excluir(item_id)

    @staticmethod
    def __conferir_extras(categoria, extras):
        if set(extras) != CAMPOS_EXTRAS[categoria]:
            raise DadoInvalidoError("Dados incompletos para este tipo de item.")

    # Números do resumo
    def contar_alimentos_e_bebidas(self):
        return self.__repo.contar(COMIDA_E_BEBIDA)

    def contar_materiais(self):
        return self.__repo.contar(MATERIAIS)

    def somar_unidades_alimentos_e_bebidas(self):
        return self.__repo.somar_unidades(COMIDA_E_BEBIDA)

    def somar_unidades_materiais(self):
        return self.__repo.somar_unidades(MATERIAIS)
