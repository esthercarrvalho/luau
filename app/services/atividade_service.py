from app.database import criar_tabelas
from app.models.atividade import AtividadeEsportiva, AtividadeRecreativa
from app.repositories.atividade_repository import AtividadeRepository
from excecoes import DadoInvalidoError

TIPOS = {
    "recreativa": AtividadeRecreativa,
    "esportiva": AtividadeEsportiva,
}


class AtividadeService:

    def __init__(self, repository=None):
        criar_tabelas()
        self.__repository = repository or AtividadeRepository()

    def cadastrar(self, tipo, nome, vagas):
        classe = TIPOS.get(str(tipo).strip().lower())
        if classe is None:
            raise DadoInvalidoError(
                "Tipo inválido. Use 'recreativa' ou 'esportiva'."
            )
        return self.__repository.criar(classe(nome, vagas))

    def listar(self):
        return self.__repository.listar()

    def buscar_por_nome(self, nome):
        return self.__repository.buscar_por_nome(nome)

    def obter(self, nome):
        return self.__repository.obter(nome)

    def editar(self, nome, novo_nome=None, vagas=None):
        return self.__repository.editar(
            nome, novo_nome=novo_nome, vagas=vagas
        )

    def excluir(self, nome):
        return self.__repository.excluir(nome)

    def inscrever(self, nome_atividade, email_convidado):
        return self.__repository.inscrever(nome_atividade, email_convidado)

    def cancelar_inscricao(self, nome_atividade, email_convidado):
        return self.__repository.desinscrever(
            nome_atividade, email_convidado
        )

    def verificar_vagas(self, nome):
        atividade = self.__repository.obter(nome)
        if atividade is None:
            raise DadoInvalidoError("Atividade não encontrada.")
        return atividade.verificar_vagas()