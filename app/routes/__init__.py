"""Rotas web. Cada módulo define um blueprint; as rotas só chamam services."""

from app.routes import atividades, inscricoes, itens, main, pessoas

MENU = (
    # (endpoint, rótulo, ícone, blueprint usado para marcar o item ativo)
    ("main.inicio", "Início", "⌂", None),
    ("pessoas.convidados", "Convidados", "♧", None),
    ("pessoas.organizadores", "Organizadores", "♙", None),
    ("atividades.listar", "Atividades", "▦", "atividades"),
    ("inscricoes.listar", "Inscrições", "✎", "inscricoes"),
    ("itens.alimentos_e_bebidas", "Alimentos e Bebidas", "♜", None),
    ("itens.materiais", "Materiais", "⬡", None),
    ("main.resumo", "Resumo", "▤", None),
)


def registrar_rotas(app):
    for modulo in (main, pessoas, atividades, inscricoes, itens):
        app.register_blueprint(modulo.bp)

    @app.context_processor
    def injetar_menu():
        return {"menu": MENU}
