from app.exceptions import DadoInvalidoError
from app.models.convidado import Convidado
from app.models.pessoa import Pessoa


class Organizador(Pessoa):
    def __init__(self, nome, idade, telefone, email, funcao, id=None):
        super().__init__(nome, idade, telefone, email, id=id)
        self.__funcao = self._validar_funcao(funcao)
        self.__convidados = []

    def _validar_funcao(self, funcao):
        if not isinstance(funcao, str) or not funcao.strip():
            raise DadoInvalidoError("A função do organizador é obrigatória.")
        return funcao.strip()

    @property
    def tipo(self):
        return "Organizador"

    @property
    def funcao(self):
        return self.__funcao

    def atualizar_dados(self, nome=None, idade=None, telefone=None,
                        email=None, funcao=None):
        nova_funcao = (self.__funcao if funcao is None
                       else self._validar_funcao(funcao))
        super().atualizar_dados(nome, idade, telefone, email)
        self.__funcao = nova_funcao

    # Relacionamento da v1: o organizador conhece os convidados que cadastrou.
    def cadastrar_convidado(self, convidado):
        if not isinstance(convidado, Convidado):
            raise DadoInvalidoError("É necessário cadastrar um Convidado.")
        if self.buscar_convidado(convidado.email) is not None:
            raise DadoInvalidoError("Este convidado já está cadastrado.")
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
        return f"{super().exibir_dados()}\nFunção: {self.funcao}"
