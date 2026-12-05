from app.exceptions import DadoInvalidoError
from app.models.item import Item


class Bebida(Item):
    def __init__(self, nome, quantidade=0, volume_ml=500, alcoolica=False, id=None):
        super().__init__(nome, quantidade, id=id)
        self.__volume_ml = self._validar_volume(volume_ml)
        self.__alcoolica = bool(alcoolica)

    @staticmethod
    def _validar_volume(volume):
        if (not isinstance(volume, (int, float)) or isinstance(volume, bool)
                or volume <= 0):
            raise DadoInvalidoError("O volume da bebida deve ser maior que zero.")
        return volume

    @property
    def categoria(self):
        return "Bebida"

    @property
    def volume_ml(self):
        return self.__volume_ml

    @property
    def alcoolica(self):
        return self.__alcoolica

    def volume_total_ml(self):
        return self.__volume_ml * self.consultar_quantidade()

    def atualizar_dados(self, nome, quantidade, volume_ml, alcoolica):
        novo_volume = self._validar_volume(volume_ml)
        self.nome = nome
        self.definir_quantidade(quantidade)
        self.__volume_ml = novo_volume
        self.__alcoolica = bool(alcoolica)

    def detalhes(self):
        return [
            ("Categoria", "Bebida"),
            ("Quantidade", str(self.quantidade)),
            ("Volume de cada unidade", f"{self.volume_ml} ml"),
            ("Alcoólica", "Sim" if self.alcoolica else "Não"),
            ("Volume total", f"{self.volume_total_ml()} ml"),
        ]

    def descrever(self):
        tipo = "alcoólica" if self.alcoolica else "sem álcool"
        return f"[Bebida] {self._resumo_base()} - {self.volume_ml} ml cada, {tipo}"
