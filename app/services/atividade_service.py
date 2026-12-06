from app.exceptions import DadoInvalidoError, RegistroNaoEncontradoError
from app.models.atividade import STATUS_VALIDOS, TIPOS_VALIDOS, criar_atividade


class AtividadeService:
    """Casos de uso de atividades."""

    STATUS_VALIDOS = STATUS_VALIDOS
    TIPOS_VALIDOS = TIPOS_VALIDOS

    def __init__(self, repositorio):
        self.__repo = repositorio

    def listar(self, busca=""):
        return self.__repo.listar(busca)

    def obter(self, atividade_id):
        atividade = self.__repo.obter(atividade_id)
        if atividade is None:
            raise RegistroNaoEncontradoError("Atividade não encontrada.")
        return atividade

    def cadastrar(self, nome, horario, limite, status, tipo):
        atividade = criar_atividade(tipo, nome, horario, limite, status)
        return self.__repo.criar(atividade)

    def atualizar(self, atividade_id, nome, horario, limite, status, tipo):
        atual = self.obter(atividade_id)
        # O construtor valida tudo, inclusive limite >= inscritos.
        nova = criar_atividade(tipo, nome, horario, limite, status,
                               ocupadas=atual.ocupadas, id=atividade_id)
        self.__repo.atualizar(atividade_id, nova)
        return self.obter(atividade_id)

    def excluir(self, atividade_id):
        atividade = self.obter(atividade_id)
        if atividade.ocupadas:
            raise DadoInvalidoError(
                "Cancele as inscrições desta atividade antes de excluí-la."
            )
        self.__repo.excluir(atividade_id)
