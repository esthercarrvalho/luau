from app.exceptions import (
    DadoInvalidoError,
    ParticipanteDuplicadoError,
    RegistroNaoEncontradoError,
)
from app.models.inscricao import Inscricao


class InscricaoService:
    """Casos de uso de inscrições (RN03, RN04, RN05 e RN06)."""

    def __init__(self, repositorio, atividades, pessoas):
        self.__repo = repositorio
        self.__atividades = atividades    # AtividadeRepository
        self.__pessoas = pessoas          # PessoaRepository

    def listar(self, busca="", atividade_id=None):
        return self.__repo.listar(busca, atividade_id)

    def inscrever(self, convidado_id, atividade_id):
        convidado = self.__pessoas.obter(convidado_id, "convidado")
        if convidado is None:
            raise DadoInvalidoError("Escolha um convidado válido.")
        atividade = self.__atividades.obter(atividade_id)
        if atividade is None:
            raise RegistroNaoEncontradoError("Atividade não encontrada.")

        if self.__repo.buscar(convidado_id, atividade_id) is not None:
            raise ParticipanteDuplicadoError(
                f"{convidado.nome} já está inscrito(a) em '{atividade.nome}'."
            )

        inscricao = Inscricao(convidado, atividade)
        inscricao.registrar()          # levanta AtividadeLotadaError sem vagas
        return self.__repo.criar(inscricao)

    def cancelar(self, inscricao_id):
        inscricao = self.__repo.obter(inscricao_id)
        if inscricao is None:
            raise RegistroNaoEncontradoError("Inscrição não encontrada.")
        inscricao.cancelar()           # a vaga volta a ficar livre
        self.__repo.excluir(inscricao_id)

    def contar(self):
        return self.__repo.contar()
