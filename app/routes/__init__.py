"""Rotas web. Cada módulo define um blueprint; as rotas só chamam services."""

from app.routes import atividades, inscricoes, itens, main, pessoas

MENU = (
    # (endpoint do link, rótulo, ícone, endpoints que marcam o item como ativo)
    ("main.inicio", "Início", "⌂", ("main.inicio",)),
    ("pessoas.convidados", "Convidados", "♧",
     ("pessoas.convidados", "pessoas.novo_convidado", "pessoas.editar_convidado")),
    ("pessoas.organizadores", "Organizadores", "♙",
     ("pessoas.organizadores", "pessoas.novo_organizador",
      "pessoas.editar_organizador")),
    ("atividades.listar", "Atividades", "▦",
     ("atividades.listar", "atividades.nova", "atividades.editar")),
    ("inscricoes.listar", "Inscrições", "✎",
     ("inscricoes.listar", "inscricoes.nova")),
    ("itens.alimentos_e_bebidas", "Alimentos e Bebidas", "♜",
     ("itens.alimentos_e_bebidas", "itens.novo_alimento_ou_bebida")),
    ("itens.materiais", "Materiais", "⬡",
     ("itens.materiais", "itens.novo_material")),
    ("main.resumo", "Resumo", "▤", ("main.resumo",)),
)


def registrar_rotas(app):
    for modulo in (main, pessoas, atividades, inscricoes, itens):
        app.register_blueprint(modulo.bp)

    @app.context_processor
    def injetar_menu():
        return {"menu": MENU}
