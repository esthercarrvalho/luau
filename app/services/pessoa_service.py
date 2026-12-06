from app.exceptions import RegistroNaoEncontradoError
from app.models.convidado import Convidado
from app.models.organizador import Organizador


class PessoaService:
    """Casos de uso de convidados e organizadores."""

    def __init__(self, repositorio):
        self.__repo = repositorio

    # Convidados
    def listar_convidados(self, busca=""):
        return self.__repo.listar("convidado", busca)

    def obter_convidado(self, convidado_id):
        return self.__obter(convidado_id, "convidado", "Convidado não encontrado.")

    def cadastrar_convidado(self, nome, idade, telefone, email, confirmado=False):
        convidado = Convidado(nome, idade, telefone, email, confirmado=confirmado)
        return self.__repo.criar(convidado)

    def atualizar_convidado(self, convidado_id, nome, idade, telefone, email,
                            confirmado=False):
        convidado = self.obter_convidado(convidado_id)
        convidado.atualizar_dados(nome=nome, idade=idade, telefone=telefone,
                                  email=email)
        if confirmado:
            convidado.confirmar_presenca()
        else:
            convidado.cancelar_presenca()
        self.__repo.atualizar(convidado_id, convidado)
        return self.obter_convidado(convidado_id)

    def excluir_convidado(self, convidado_id):
        self.obter_convidado(convidado_id)
        self.__repo.excluir(convidado_id)

    def contar_convidados(self):
        return self.__repo.contar("convidado")

    # Organizadores
    def listar_organizadores(self, busca=""):
        return self.__repo.listar("organizador", busca)

    def obter_organizador(self, organizador_id):
        return self.__obter(organizador_id, "organizador",
                            "Organizador não encontrado.")

    def cadastrar_organizador(self, nome, idade, telefone, email, funcao):
        organizador = Organizador(nome, idade, telefone, email, funcao)
        return self.__repo.criar(organizador)

    def atualizar_organizador(self, organizador_id, nome, idade, telefone, email,
                              funcao):
        organizador = self.obter_organizador(organizador_id)
        organizador.atualizar_dados(nome=nome, idade=idade, telefone=telefone,
                                    email=email, funcao=funcao)
        self.__repo.atualizar(organizador_id, organizador)
        return self.obter_organizador(organizador_id)

    def excluir_organizador(self, organizador_id):
        self.obter_organizador(organizador_id)
        self.__repo.excluir(organizador_id)

    def contar_organizadores(self):
        return self.__repo.contar("organizador")

    def __obter(self, pessoa_id, tipo, mensagem):
        pessoa = self.__repo.obter(pessoa_id, tipo)
        if pessoa is None:
            raise RegistroNaoEncontradoError(mensagem)
        return pessoa
