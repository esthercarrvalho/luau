from app.models.pessoa import Pessoa
from app.models.convidado import Convidado




class Organizador(Pessoa):
    def __init__(self, nome, idade, telefone, email, funcao):
        super().__init__(nome, idade, telefone, email)


        if not isinstance(funcao, str) or not funcao.strip():
            raise ValueError("A função do organizador é obrigatória.")


        self.__funcao = funcao.strip()
        self.__convidados = []


    @property
    def funcao(self):
        return self.__funcao


    def cadastrar_convidado(self, convidado):
        if not isinstance(convidado, Convidado):
            raise TypeError("É necessário cadastrar um Convidado.")


        for pessoa in self.__convidados:
            if pessoa.email == convidado.email:
                raise ValueError("Este convidado já está cadastrado.")


        self.__convidados.append(convidado)
        return "Convidado cadastrado com sucesso!"


    def buscar_convidado(self, email):
        for convidado in self.__convidados:
            if convidado.email == email:
                return convidado


        return None


    def remover_convidado(self, email):
        convidado = self.buscar_convidado(email)


        if convidado is None:
            return "Convidado não encontrado."


        self.__convidados.remove(convidado)
        return "Convidado removido com sucesso!"


    def listar_convidados(self):
        return self.__convidados.copy()


    def exibir_dados(self):
        return (
            f"{super().exibir_dados()}\n"
            f"Função: {self.funcao}"
        )


    def __str__(self):
        return self.exibir_dados()