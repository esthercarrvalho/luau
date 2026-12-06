from app.models.item import Item


class Material(Item):
    def __init__(self, nome, quantidade=0, reutilizavel=True, id=None):
        super().__init__(nome, quantidade, id=id)
        self.__reutilizavel = bool(reutilizavel)

    @property
    def categoria(self):
        return "Material"

    @property
    def reutilizavel(self):
        return self.__reutilizavel

    def atualizar_dados(self, nome, quantidade, reutilizavel):
        self.nome = nome
        self.definir_quantidade(quantidade)
        self.__reutilizavel = bool(reutilizavel)

    def detalhes(self):
        return [
            ("Categoria", "Material"),
            ("Quantidade", str(self.quantidade)),
            ("Tipo", "Reutilizável" if self.reutilizavel else "Descartável"),
        ]

    def descrever(self):
        tipo = "reutilizável" if self.reutilizavel else "descartável"
        return f"[Material] {self._resumo_base()} - {tipo}"
