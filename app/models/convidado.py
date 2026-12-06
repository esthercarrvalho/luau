from app.models.pessoa import Pessoa


class Convidado(Pessoa):
    def __init__(self, nome, idade, telefone, email, confirmado=False, id=None):
        super().__init__(nome, idade, telefone, email, id=id)
        self.__confirmado = bool(confirmado)

    @property
    def tipo(self):
        return "Convidado"

    @property
    def confirmado(self):
        return self.__confirmado

    def confirmar_presenca(self):
        self.__confirmado = True
        return "Presença confirmada!"

    def cancelar_presenca(self):
        self.__confirmado = False
        return "Presença cancelada!"

    def exibir_dados(self):
        status = "Confirmado" if self.confirmado else "Pendente"
        return f"{super().exibir_dados()}\nPresença: {status}"
