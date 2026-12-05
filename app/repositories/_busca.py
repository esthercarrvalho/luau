def padrao_like(texto):
    """Prepara um texto de busca para LIKE ... ESCAPE '\\' (trata % e _)."""
    texto = (texto or "").strip().casefold()
    for especial in ("\\", "%", "_"):
        texto = texto.replace(especial, "\\" + especial)
    return f"%{texto}%"


def nome_em_uso(con, tabela, nome, ignorar_id=None):
    """True se outro registro da tabela já tem este nome.

    O SQLite só ignora maiúsculas de letras ASCII (``Água`` e ``ÁGUA`` seriam
    nomes diferentes), então a comparação é refeita aqui com ``casefold``.
    ``tabela`` vem sempre de constantes do código, nunca do usuário.
    """
    if tabela not in ("itens", "atividades"):
        raise ValueError("tabela inválida")
    alvo = nome.casefold()
    for linha in con.execute(f"SELECT id, nome FROM {tabela}"):
        if linha["id"] != ignorar_id and linha["nome"].casefold() == alvo:
            return True
    return False
