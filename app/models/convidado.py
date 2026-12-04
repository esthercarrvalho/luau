

from app.models.pessoa import Pessoa




class Convidado(Pessoa):
    def __init__(self, nome, idade, telefone, email):
        super().__init__(nome, idade, telefone, email)


        self.__confirmado = False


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


        return (
            f"{super().exibir_dados()}\n"
            f"Presença: {status}"
        )


    def __str__(self):
        return self.exibir_dados()