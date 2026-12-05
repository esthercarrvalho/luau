from datetime import date

from app.exceptions import DadoInvalidoError
from app.models.item import Item


class Alimento(Item):
    def __init__(self, nome, quantidade=0, validade=None, vegetariano=False, id=None):
        super().__init__(nome, quantidade, id=id)
        self.__validade = self._validar_validade(validade)
        self.__vegetariano = bool(vegetariano)

    @staticmethod
    def _validar_validade(validade):
        """Aceita None/vazio ou uma data no formato AAAA-MM-DD."""
        if validade is None or validade == "":
            return None
        try:
            return date.fromisoformat(validade).isoformat()
        except (TypeError, ValueError):
            raise DadoInvalidoError(
                "A validade deve ser uma data válida (AAAA-MM-DD)."
            ) from None

    @property
    def categoria(self):
        return "Alimento"

    @property
    def validade(self):
        return self.__validade

    @property
    def vegetariano(self):
        return self.__vegetariano

    def atualizar_dados(self, nome, quantidade, validade, vegetariano):
        nova_validade = self._validar_validade(validade)
        self.nome = nome
        self.definir_quantidade(quantidade)
        self.__validade = nova_validade
        self.__vegetariano = bool(vegetariano)

    def detalhes(self):
        validade = (date.fromisoformat(self.validade).strftime("%d/%m/%Y")
                    if self.validade else "não informada")
        return [
            ("Categoria", "Alimento"),
            ("Quantidade", str(self.quantidade)),
            ("Vegetariano", "Sim" if self.vegetariano else "Não"),
            ("Validade", validade),
        ]

    def descrever(self):
        extra = "vegetariano" if self.vegetariano else "contém carne/derivados"
        validade = f", validade: {self.validade}" if self.validade else ""
        return f"[Alimento] {self._resumo_base()} - {extra}{validade}"
