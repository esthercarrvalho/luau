from app.database import criar_tabelas
from app.models.convidado import Convidado
from app.models.organizador import Organizador
from app.repositories.pessoa_repository import PessoaRepository


class PessoaService:

    def __init__(self, repository=None):
        criar_tabelas()
        self.__repository = repository or PessoaRepository()

    def cadastrar_convidado(self, nome, idade, telefone, email):
        convidado = Convidado(nome, idade, telefone, email)
        return self.__repository.criar(convidado)

    def cadastrar_organizador(self, nome, idade, telefone, email, funcao):
        organizador = Organizador(nome, idade, telefone, email, funcao)
        return self.__repository.criar(organizador)

    def listar(self):
        return self.__repository.listar()

    def buscar_por_nome(self, nome):
        return self.__repository.buscar_por_nome(nome)

    def buscar_por_email(self, email):
        return self.__repository.buscar_por_email(email)

    def editar(self, email, nome=None, idade=None,
               telefone=None, novo_email=None):
        return self.__repository.editar(
            email, nome=nome, idade=idade,
            telefone=telefone, novo_email=novo_email,
        )

    def confirmar_presenca(self, email):
        convidado = self.__repository.buscar_por_email(email)
        if not isinstance(convidado, Convidado):
            return None
        mensagem = convidado.confirmar_presenca()
        self.__repository.atualizar_confirmacao(email, True)
        return mensagem

    def cancelar_presenca(self, email):
        convidado = self.__repository.buscar_por_email(email)
        if not isinstance(convidado, Convidado):
            return None
        mensagem = convidado.cancelar_presenca()
        self.__repository.atualizar_confirmacao(email, False)
        return mensagem

    def excluir(self, email):
        return self.__repository.excluir(email)