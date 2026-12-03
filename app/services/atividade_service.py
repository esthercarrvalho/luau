"""PROVISÓRIO: service de atividades (em memória).

Contrato que a Camyla deve manter ao trocar este arquivo pela versão real:

    listar(busca="")           -> lista de Atividade
    obter(atividade_id)        -> Atividade (ou RegistroNaoEncontradoError)
    cadastrar(nome, horario, limite, status, tipo)   -> Atividade
    atualizar(atividade_id, nome, horario, limite, status, tipo) -> Atividade
    excluir(atividade_id)      -> None

Cada Atividade devolvida precisa ter: id, nome, horario, limite, status,
tipo, ocupadas, vagas e lotada. Dados inválidos levantam DadoInvalidoError.
O módulo também expõe STATUS_VALIDOS e TIPOS_VALIDOS (tuplas de texto), que
alimentam as listas do formulário.
"""

import re
from dataclasses import dataclass

from app.exceptions import DadoInvalidoError, RegistroNaoEncontradoError
from app.services import _memoria

STATUS_VALIDOS = ("Confirmada", "Pendente")
TIPOS_VALIDOS = ("Esportiva", "Recreativa")
_HORARIO = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


@dataclass(frozen=True)
class Atividade:
    id: int
    nome: str
    horario: str
    limite: int
    status: str
    tipo: str
    ocupadas: int

    @property
    def vagas(self):
        return self.limite - self.ocupadas

    @property
    def lotada(self):
        return self.vagas <= 0


def _ocupadas(atividade_id):
    return sum(
        1 for i in _memoria.inscricoes.values()
        if i["atividade_id"] == atividade_id
    )


def _montar(atividade_id):
    dados = _memoria.atividades[atividade_id]
    return Atividade(id=atividade_id, ocupadas=_ocupadas(atividade_id), **dados)


def _validar(nome, horario, limite, status, tipo):
    nome = (nome or "").strip()
    if not nome:
        raise DadoInvalidoError("O nome da atividade não pode ser vazio.")
    if not _HORARIO.match(horario or ""):
        raise DadoInvalidoError("Informe o horário no formato HH:MM, por exemplo 15:30.")
    if not isinstance(limite, int) or isinstance(limite, bool) or limite <= 0:
        raise DadoInvalidoError("O limite de participantes deve ser maior que zero.")
    if status not in STATUS_VALIDOS:
        raise DadoInvalidoError("Escolha um status válido para a atividade.")
    if tipo not in TIPOS_VALIDOS:
        raise DadoInvalidoError("Escolha um tipo válido para a atividade.")
    return {"nome": nome, "horario": horario, "limite": limite,
            "status": status, "tipo": tipo}


def listar(busca=""):
    busca = (busca or "").strip().lower()
    return [
        _montar(i) for i, d in _memoria.atividades.items()
        if busca in d["nome"].lower()
    ]


def obter(atividade_id):
    if atividade_id not in _memoria.atividades:
        raise RegistroNaoEncontradoError("Atividade não encontrada.")
    return _montar(atividade_id)


def cadastrar(nome, horario, limite, status, tipo):
    dados = _validar(nome, horario, limite, status, tipo)
    novo_id = _memoria.proximo_id()
    _memoria.atividades[novo_id] = dados
    return _montar(novo_id)


def atualizar(atividade_id, nome, horario, limite, status, tipo):
    obter(atividade_id)
    dados = _validar(nome, horario, limite, status, tipo)
    if limite < _ocupadas(atividade_id):
        raise DadoInvalidoError(
            "O limite não pode ser menor que o número de inscritos."
        )
    _memoria.atividades[atividade_id] = dados
    return _montar(atividade_id)


def excluir(atividade_id):
    obter(atividade_id)
    if _ocupadas(atividade_id):
        raise DadoInvalidoError(
            "Cancele as inscrições desta atividade antes de excluí-la."
        )
    del _memoria.atividades[atividade_id]
