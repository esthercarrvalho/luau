import re

from app.exceptions import AtividadeLotadaError, DadoInvalidoError

STATUS_VALIDOS = ("Confirmada", "Pendente")
TIPOS_VALIDOS = ("Esportiva", "Recreativa")
_HORARIO = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


class Atividade:
    """Atividade do luau. ``ocupadas`` é o número de inscrições registradas."""

    TIPO = "Atividade"

    def __init__(self, nome, horario, limite, status="Pendente", ocupadas=0, id=None):
        self.__id = id
        self.__ocupadas = ocupadas
        self.__nome = self._validar_nome(nome)
        self.__horario = self._validar_horario(horario)
        self.__limite = self._validar_limite(limite)
        self.__status = self._validar_status(status)

    # Validações
    def _validar_nome(self, nome):
        if not isinstance(nome, str) or not nome.strip():
            raise DadoInvalidoError("O nome da atividade não pode ser vazio.")
        return nome.strip()

    def _validar_horario(self, horario):
        if not isinstance(horario, str) or not _HORARIO.match(horario):
            raise DadoInvalidoError(
                "Informe o horário no formato HH:MM, por exemplo 15:30."
            )
        return horario

    def _validar_limite(self, limite):
        if not isinstance(limite, int) or isinstance(limite, bool) or limite <= 0:
            raise DadoInvalidoError(
                "O limite de participantes deve ser maior que zero."
            )
        if limite < self.__ocupadas:
            raise DadoInvalidoError(
                "O limite não pode ser menor que o número de inscritos."
            )
        return limite

    def _validar_status(self, status):
        if status not in STATUS_VALIDOS:
            raise DadoInvalidoError("Escolha um status válido para a atividade.")
        return status

    # Getters
    @property
    def id(self):
        return self.__id

    @property
    def nome(self):
        return self.__nome

    @property
    def horario(self):
        return self.__horario

    @property
    def limite(self):
        return self.__limite

    @property
    def status(self):
        return self.__status

    @property
    def tipo(self):
        return self.TIPO

    @property
    def ocupadas(self):
        return self.__ocupadas

    @property
    def vagas(self):
        return self.__limite - self.__ocupadas

    @property
    def lotada(self):
        return self.vagas <= 0

    # Regras de vagas
    def verificar_vagas(self):
        return not self.lotada

    def reservar_vaga(self):
        if self.lotada:
            raise AtividadeLotadaError(f"Sem vagas em '{self.nome}'.")
        self.__ocupadas += 1

    def liberar_vaga(self):
        if self.__ocupadas <= 0:
            raise DadoInvalidoError(f"Não há inscrições em '{self.nome}'.")
        self.__ocupadas -= 1

    def atualizar_dados(self, nome=None, horario=None, limite=None, status=None):
        novo_nome = self.__nome if nome is None else self._validar_nome(nome)
        novo_horario = (self.__horario if horario is None
                        else self._validar_horario(horario))
        novo_limite = (self.__limite if limite is None
                       else self._validar_limite(limite))
        novo_status = (self.__status if status is None
                       else self._validar_status(status))
        self.__nome = novo_nome
        self.__horario = novo_horario
        self.__limite = novo_limite
        self.__status = novo_status

    def descrever(self):
        return self.exibir_dados()

    def exibir_dados(self):
        return (
            f"{self.tipo}: {self.nome} às {self.horario} "
            f"({self.vagas}/{self.limite} vagas livres)"
        )

    def __str__(self):
        return self.exibir_dados()


class AtividadeRecreativa(Atividade):
    TIPO = "Recreativa"


class AtividadeEsportiva(Atividade):
    TIPO = "Esportiva"


CLASSES_POR_TIPO = {
    "Recreativa": AtividadeRecreativa,
    "Esportiva": AtividadeEsportiva,
}


def criar_atividade(tipo, nome, horario, limite, status="Pendente",
                    ocupadas=0, id=None):
    """Instancia a subclasse certa a partir do texto do tipo."""
    classe = CLASSES_POR_TIPO.get(tipo)
    if classe is None:
        raise DadoInvalidoError("Escolha um tipo válido para a atividade.")
    return classe(nome, horario, limite, status, ocupadas, id)
