from excecoes import (
    AtividadeLotadaError,
    DadoInvalidoError,
    ParticipanteDuplicadoError,
)


class Atividade:
    TIPO = "Atividade"

    def __init__(self, nome, vagas):
        self.__nome = self._validar_nome(nome)
        self.__vagas = self._validar_vagas(vagas)
        self.__participantes = []

    # Validações
    def _validar_nome(self, nome):
        if not isinstance(nome, str) or not nome.strip():
            raise DadoInvalidoError("O nome da atividade é obrigatório.")
        return nome.strip()

    def _validar_vagas(self, vagas):
        if not isinstance(vagas, int) or isinstance(vagas, bool) or vagas <= 0:
            raise DadoInvalidoError(
                "O número de vagas deve ser um inteiro maior que zero."
            )
        return vagas

    # Getters
    @property
    def nome(self):
        return self.__nome

    @property
    def vagas(self):
        return self.__vagas

    @property
    def tipo(self):
        return self.TIPO

    @property
    def participantes(self):
        return self.__participantes.copy()

    @property
    def vagas_disponiveis(self):
        return self.__vagas - len(self.__participantes)

    # Vagas e participantes
    def verificar_vagas(self):
        return self.vagas_disponiveis > 0

    def adicionar_participante(self, convidado):
        if convidado in self.__participantes:
            raise ParticipanteDuplicadoError(
                f"Convidado já inscrito em '{self.nome}'."
            )
        if not self.verificar_vagas():
            raise AtividadeLotadaError(f"Sem vagas em '{self.nome}'.")
        self.__participantes.append(convidado)

    def remover_participante(self, convidado):
        if convidado not in self.__participantes:
            raise DadoInvalidoError(
                f"Convidado não está inscrito em '{self.nome}'."
            )
        self.__participantes.remove(convidado)

    def exibir_dados(self):
        return (
            f"{self.tipo}: {self.nome} "
            f"({self.vagas_disponiveis}/{self.vagas} vagas livres)"
        )

    def __str__(self):
        return self.exibir_dados()


class AtividadeRecreativa(Atividade):
    TIPO = "Recreativa"


class AtividadeEsportiva(Atividade):
    TIPO = "Esportiva"