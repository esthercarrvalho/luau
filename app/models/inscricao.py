from datetime import datetime

from app.exceptions import DadoInvalidoError


class Inscricao:
    """Liga um Convidado a uma Atividade (relacionamento do domínio)."""

    def __init__(self, convidado, atividade, id=None, data=None):
        if convidado is None or atividade is None:
            raise DadoInvalidoError("Convidado e atividade são obrigatórios.")
        self.__id = id
        self.__convidado = convidado
        self.__atividade = atividade
        self.__data = data
        self.__registrada = data is not None

    @property
    def id(self):
        return self.__id

    @property
    def convidado(self):
        return self.__convidado

    @property
    def atividade(self):
        return self.__atividade

    @property
    def registrada(self):
        return self.__registrada

    @property
    def data(self):
        return self.__data

    # Atalhos usados pelas listagens (as telas não leem objetos internos).
    @property
    def convidado_id(self):
        return self.__convidado.id

    @property
    def convidado_nome(self):
        return self.__convidado.nome

    @property
    def atividade_id(self):
        return self.__atividade.id

    @property
    def atividade_nome(self):
        return self.__atividade.nome

    def verificar_vagas(self):
        return self.__atividade.verificar_vagas()

    def registrar(self):
        """Regras RN03/RN04: sem vaga ou já registrada, levanta exceção."""
        if self.__registrada:
            raise DadoInvalidoError("Esta inscrição já foi registrada.")
        self.__atividade.reservar_vaga()
        self.__registrada = True
        self.__data = datetime.now().isoformat(timespec="seconds")

    def cancelar(self):
        """Regra RN06: só cancela o que foi registrado; a vaga volta a ficar livre."""
        if not self.__registrada:
            raise DadoInvalidoError("Inscrição ainda não registrada.")
        self.__atividade.liberar_vaga()
        self.__registrada = False

    def __str__(self):
        status = "confirmada" if self.__registrada else "pendente"
        return (f"Inscrição de {self.convidado_nome} em "
                f"{self.atividade_nome} ({status})")
