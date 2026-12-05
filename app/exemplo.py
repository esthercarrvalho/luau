"""Dados de exemplo para demonstração (os mesmos da versão 1).

Usa os services, então passa pelas mesmas regras e validações da aplicação.
Uso: ``python popular_exemplo.py``.
"""


def popular(servicos):
    """Cadastra os dados de exemplo. Devolve False se o banco já tinha dados."""
    if (servicos.pessoas.contar_convidados() or servicos.atividades.listar()
            or servicos.itens.contar_materiais()
            or servicos.itens.contar_alimentos_e_bebidas()):
        return False

    convidados = {}
    for nome, idade, telefone, email in (
        ("Ana Silva", 22, "84 99999-0001", "ana@email.com"),
        ("Bruno Santos", 25, "84 99999-0002", "bruno@email.com"),
        ("Carla Souza", 30, "84 99999-0003", "carla@email.com"),
        ("Diego Lima", 28, "84 99999-0004", "diego@email.com"),
    ):
        convidados[nome] = servicos.pessoas.cadastrar_convidado(
            nome, idade, telefone, email, confirmado=nome != "Diego Lima")
    servicos.pessoas.cadastrar_organizador(
        "Esther", 21, "84 98888-0001", "esther@email.com", "Coordenação geral")

    atividades = {}
    for nome, horario, limite, status, tipo in (
        ("Vôlei de Praia", "15:00", 20, "Confirmada", "Esportiva"),
        ("Caça ao Tesouro", "16:00", 15, "Confirmada", "Recreativa"),
        ("Aula de Dança", "17:00", 25, "Pendente", "Recreativa"),
        ("Futebol de Areia", "18:00", 22, "Confirmada", "Esportiva"),
        ("Karaokê", "20:00", 30, "Pendente", "Recreativa"),
    ):
        atividades[nome] = servicos.atividades.cadastrar(
            nome, horario, limite, status, tipo)

    for convidado, atividade in (("Ana Silva", "Vôlei de Praia"),
                                 ("Bruno Santos", "Caça ao Tesouro"),
                                 ("Carla Souza", "Aula de Dança")):
        servicos.inscricoes.inscrever(convidados[convidado].id,
                                      atividades[atividade].id)

    itens = servicos.itens
    itens.cadastrar("Alimento", "Hambúrguer", 50, validade="2026-12-31", vegetariano=False)
    itens.cadastrar("Alimento", "Frutas", 20, validade=None, vegetariano=True)
    itens.cadastrar("Alimento", "Salgadinhos", 40, validade="2027-03-15", vegetariano=True)
    itens.cadastrar("Bebida", "Refrigerante", 30, volume_ml=350, alcoolica=False)
    itens.cadastrar("Bebida", "Água", 50, volume_ml=500, alcoolica=False)
    itens.cadastrar("Material", "Mesas", 10, reutilizavel=True)
    itens.cadastrar("Material", "Cadeiras", 50, reutilizavel=True)
    itens.cadastrar("Material", "Decoração", 1, reutilizavel=True)
    itens.cadastrar("Material", "Caixas Térmicas", 5, reutilizavel=True)
    itens.cadastrar("Material", "Copos Descartáveis", 200, reutilizavel=False)
    return True
