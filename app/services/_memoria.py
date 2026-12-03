"""PROVISÓRIO: dados em memória para as telas funcionarem antes do banco.

Este módulo existe só até os repositories da Camyla e da Kauany ficarem
prontos. Ele não faz parte da arquitetura final: quando os services reais
substituírem os arquivos provisórios de ``app/services/``, este arquivo pode
ser apagado.
"""

from itertools import count

_ids = count(1)

atividades = {}
inscricoes = {}
convidados = {}
organizadores = {}
itens = []        # lista de (nome, quantidade, categoria)
materiais = []    # lista de (nome, quantidade, categoria)


def proximo_id():
    return next(_ids)


def resetar():
    """Volta aos dados de exemplo da versão 1."""
    global _ids
    _ids = count(1)
    for colecao in (atividades, inscricoes, convidados, organizadores):
        colecao.clear()
    itens.clear()
    materiais.clear()

    for nome in ("Ana Silva", "Bruno Santos", "Carla Souza", "Diego Lima"):
        convidados[proximo_id()] = nome
    organizadores[proximo_id()] = "Esther"

    for nome, horario, limite, status, tipo in (
        ("Vôlei de Praia", "15:00", 20, "Confirmada", "Esportiva"),
        ("Caça ao Tesouro", "16:00", 15, "Confirmada", "Recreativa"),
        ("Aula de Dança", "17:00", 25, "Pendente", "Recreativa"),
        ("Futebol de Areia", "18:00", 22, "Confirmada", "Esportiva"),
        ("Karaokê", "20:00", 30, "Pendente", "Recreativa"),
    ):
        atividades[proximo_id()] = {
            "nome": nome, "horario": horario, "limite": limite,
            "status": status, "tipo": tipo,
        }

    itens.extend([("Hambúrguer", 50, "Alimento"), ("Refrigerante", 30, "Bebida"),
                  ("Água", 50, "Bebida"), ("Frutas", 20, "Alimento"),
                  ("Salgadinhos", 40, "Alimento")])
    materiais.extend([("Mesas", 10, "Estrutura"), ("Cadeiras", 50, "Estrutura"),
                      ("Decoração", 1, "Decoração"),
                      ("Caixas Térmicas", 5, "Equipamento"),
                      ("Iluminação", 2, "Equipamento")])

    ids_convidados = list(convidados)
    ids_atividades = list(atividades)
    for convidado, atividade in ((0, 0), (1, 1), (2, 2)):
        inscricoes[proximo_id()] = {
            "convidado_id": ids_convidados[convidado],
            "atividade_id": ids_atividades[atividade],
        }


resetar()
