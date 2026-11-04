import inspect
import tkinter as tk
from tkinter import messagebox, simpledialog

from luau.excecoes import EventoError, DadoInvalidoError
from luau.inscricao import Inscricao
from luau.itens.alimento import Alimento
from luau.itens.bebida import Bebida
from luau.itens.material import Material
from luau.itens.gerenciador_itens import GerenciadorItens

try:
    from atividades.esportiva import AtividadeEsportiva
    from atividades.recreativa import AtividadeRecreativa

except ImportError:

    class _AtividadeProvisoria:
        def __init__(self, nome, horario, limite):
            if not nome.strip():
                raise DadoInvalidoError(
                    "O nome da atividade não pode ser vazio."
                )

            if limite <= 0:
                raise DadoInvalidoError(
                    "O limite de participantes deve ser maior que zero."
                )

            self.nome = nome
            self.horario = horario
            self.limite = limite
            self.status = "Pendente"
            self.participantes = []

        def verificar_vagas(self):
            return len(self.participantes) < self.limite

        def adicionar_participante(self, convidado):
            self.participantes.append(convidado)

        def remover_participante(self, convidado):
            self.participantes.remove(convidado)

        def descrever(self):
            return (
                f"{self.nome} às {self.horario} "
                f"({len(self.participantes)}/{self.limite} vagas)"
            )

    class AtividadeEsportiva(_AtividadeProvisoria):
        pass

    class AtividadeRecreativa(_AtividadeProvisoria):
        pass


# Cores da interface
AZUL = "#12294A"
AZUL_ATIVO = "#1E4A8C"
FUNDO = "#FAF8F6"
TEXTO = "#1B2433"
BORDA = "#D5D8DE"
VERMELHO = "#E8554E"
ROXO = "#5B3FC8"
VERDE = "#2F9E6E"
LARANJA = "#F5A02B"
AZUL_ICONE = "#0E7FB5"

FONTE = "Georgia"
ALTURA = 46

CORES_STATUS = {
    "Confirmado": ("#CDEBD6", "#1F7A4D"),
    "Pendente": ("#FDE3A7", "#8A5A00")
}

CORES_CATEGORIA = {
    "Alimento": ("#CDEBD6", "#1F7A4D"),
    "Bebida": ("#BFE8CF", "#1F7A4D")
}


def pegar(obj, *nomes, padrao="-"):
    for nome in nomes:
        if hasattr(obj, nome):
            return getattr(obj, nome)

    return padrao


def definir(obj, nomes, valor):
    for nome in nomes:
        if hasattr(obj, nome):
            setattr(obj, nome, valor)
            return


def como_lista(fonte):
    return fonte.listar() if hasattr(fonte, "listar") else list(fonte)


NOMES_LIMITE = (
    "limite",
    "limite_vagas",
    "vagas",
    "capacidade"
)


def criar_atividade(tipo, nome, horario, limite):
    classe = (
        AtividadeEsportiva
        if tipo == "Esportiva"
        else AtividadeRecreativa
    )

    conhecidos = {
        "nome": nome,
        "horario": horario,
        "hora": horario
    }

    for n in NOMES_LIMITE:
        conhecidos[n] = limite

    argumentos = {}

    for param in inspect.signature(classe.__init__).parameters.values():

        if param.name == "self" or param.kind in (
            param.VAR_POSITIONAL,
            param.VAR_KEYWORD
        ):
            continue

        if param.name in conhecidos:
            argumentos[param.name] = conhecidos[param.name]

        elif param.default is param.empty:
            valor = simpledialog.askstring(
                "Nova atividade",
                param.name.replace("_", " ").capitalize() + ":"
            )

            if valor is None:
                raise DadoInvalidoError("Cadastro cancelado.")

            argumentos[param.name] = valor

    return classe(**argumentos)


def criar_sidebar(pai, ativo, navegar):
    barra = tk.Frame(pai, bg=AZUL, width=210)
    barra.pack(side="left", fill="y")
    barra.pack_propagate(False)

    tk.Label(
        barra,
        text="🌺 Luau",
        bg=AZUL,
        fg="white",
        font=(FONTE, 22)
    ).pack(anchor="w", padx=15, pady=25)

    def item(chave, texto, lado):
        cor = AZUL_ATIVO if chave == ativo else AZUL

        botao = tk.Label(
            barra,
            text=texto,
            bg=cor,
            fg="white",
            font=(FONTE, 11),
            anchor="w",
            padx=12,
            pady=8,
            cursor="hand2"
        )

        botao.pack(side=lado, fill="x", padx=10, pady=2)

        botao.bind(
            "<Button-1>",
            lambda e: navegar(chave)
        )

    menu = [
        ("inicio", "🏠  Início"),
        ("convidados", "👥  Convidados"),
        ("atividades", "📅  Atividades"),
        ("itens", "🍴  Comida de Bebidas"),
        ("materiais", "📦  Materiais"),
        ("resumo", "📄  Resumo")
    ]

    for chave, texto in menu:
        item(chave, texto, "top")

    item("sair", "⎋  Sair", "bottom")
    item("configuracao", "⚙  Configuração", "bottom")


def bolinha(pai, cor, emoji, tamanho, fundo):
    c = tk.Canvas(
        pai,
        width=tamanho,
        height=tamanho,
        bg=fundo,
        highlightthickness=0
    )

    c.create_oval(
        1,
        1,
        tamanho - 1,
        tamanho - 1,
        fill=cor,
        outline=cor
    )

    c.create_text(
        tamanho / 2,
        tamanho / 2,
        text=emoji,
        fill="white",
        font=(FONTE, tamanho // 3)
    )

    return c


def cabecalho(
    pai,
    cor,
    emoji,
    titulo,
    subtitulo,
    botao=None,
    cor_botao=None,
    comando=None
):
    topo = tk.Frame(pai, bg=FUNDO)
    topo.pack(fill="x", pady=(0, 15))

    bolinha(
        topo,
        cor,
        emoji,
        64,
        FUNDO
    ).pack(side="left")

    textos = tk.Frame(topo, bg=FUNDO)
    textos.pack(side="left", padx=15)

    tk.Label(
        textos,
        text=titulo,
        bg=FUNDO,
        fg=TEXTO,
        font=("Arial", 22, "bold")
    ).pack(anchor="w")

    tk.Label(
        textos,
        text=subtitulo,
        bg=FUNDO,
        fg=AZUL,
        font=(FONTE, 12)
    ).pack(anchor="w")

    if botao:
        tk.Button(
            topo,
            text=botao,
            bg=cor_botao,
            fg="white",
            font=(FONTE, 11, "bold"),
            relief="flat",
            padx=15,
            pady=6,
            cursor="hand2",
            command=comando
        ).pack(side="right", anchor="n")


class TelaTabela(tk.Frame):
    CHAVE = ""
    COR_ICONE = VERMELHO
    ICONE = "📅"
    TITULO = ""
    SUBTITULO = ""
    BOTAO = ""
    COR_BOTAO = ROXO
    COR_CABECALHO = "#D9D9D9"
    COLUNAS = []
    POR_PAGINA = 5

    def __init__(self, janela, dados, navegar):
        super().__init__(janela, bg=FUNDO)

        self.dados = dados
        self.pagina = 1

        criar_sidebar(self, self.CHAVE, navegar)

        area = tk.Frame(self, bg=FUNDO)

        area.pack(
            side="left",
            fill="both",
            expand=True,
            padx=34,
            pady=26
        )

        cabecalho(
            area,
            self.COR_ICONE,
            self.ICONE,
            self.TITULO,
            self.SUBTITULO,
            self.BOTAO,
            self.COR_BOTAO,
            self.novo
        )

        busca = tk.Frame(
            area,
            bg="white",
            highlightbackground=BORDA,
            highlightthickness=1
        )

        busca.pack(fill="x", pady=(0, 12))

        tk.Label(
            busca,
            text="🔍",
            bg="white",
            fg="gray"
        ).pack(side="left", padx=10, pady=8)

        self.entrada = tk.Entry(
            busca,
            bd=0,
            bg="white",
            font=(FONTE, 12)
        )

        self.entrada.pack(side="left", fill="x", expand=True)

        self.entrada.insert(0, "Buscar por nome...")

        self.entrada.bind(
            "<FocusIn>",
            self.limpar_busca
        )

        self.entrada.bind(
            "<KeyRelease>",
            lambda e: self.ir(1)
        )

        self.extra(area)

        self.cab_tabela = tk.Frame(area, bg=FUNDO)
        self.cab_tabela.pack(fill="x")

        self.corpo = tk.Frame(area, bg=FUNDO)
        self.corpo.pack(fill="x", pady=4)

        self.rodape = tk.Frame(area, bg=FUNDO)
        self.rodape.pack(fill="x")

        celulas = self.criar_linha(
            self.cab_tabela,
            self.COR_CABECALHO,
            52,
            self.COR_CABECALHO
        )

        for celula, (titulo, largura) in zip(
            celulas,
            self.COLUNAS
        ):
            tk.Label(
                celula,
                text=titulo,
                bg=self.COR_CABECALHO,
                fg=TEXTO,
                font=(FONTE, 12, "bold"),
                justify="left"
            ).pack(side="left", padx=10)

    def extra(self, area):
        pass

    def limpar_busca(self, evento):
        if self.entrada.get() == "Buscar por nome...":
            self.entrada.delete(0, "end")

    def termo(self):
        texto = self.entrada.get().strip().lower()

        if texto == "buscar por nome...":
            return ""

        return texto

    def criar_linha(self, pai, cor, altura, borda):
        linha = tk.Frame(
            pai,
            bg=cor,
            height=altura,
            highlightbackground=borda,
            highlightthickness=1
        )

        linha.pack(fill="x", pady=2)

        celulas = []

        for titulo, largura in self.COLUNAS:
            celula = tk.Frame(
                linha,
                bg=cor,
                width=largura,
                height=altura
            )

            celula.pack(side="left")
            celula.pack_propagate(False)

            celulas.append(celula)

        return celulas

    def texto(self, celula, valor, negrito=False):
        estilo = "bold" if negrito else "normal"

        tk.Label(
            celula,
            text=valor,
            bg="white",
            fg=TEXTO,
            font=(FONTE, 12, estilo)
        ).pack(side="left", padx=10)

    def badge(self, celula, valor, fundo, letra):
        tk.Label(
            celula,
            text=valor,
            bg=fundo,
            fg=letra,
            font=("Arial", 9, "bold"),
            padx=10,
            pady=2
        ).pack(side="left", padx=10)

    def acoes(self, celula, obj):
        lapis = tk.Label(
            celula,
            text="✎",
            bg="white",
            fg=AZUL,
            font=("Arial", 14),
            cursor="hand2"
        )

        lapis.pack(side="left", padx=(10, 12))

        lapis.bind(
            "<Button-1>",
            lambda e: self.editar(obj)
        )

        lixo = tk.Label(
            celula,
            text="🗑",
            bg="white",
            fg=VERMELHO,
            font=("Arial", 13),
            cursor="hand2"
        )

        lixo.pack(side="left")

        lixo.bind(
            "<Button-1>",
            lambda e: self.excluir(obj)
        )

    def atualizar(self):
        lista = self.buscar(self.termo())

        self.total = max(
            1,
            -(-len(lista) // self.POR_PAGINA)
        )

        self.pagina = min(self.pagina, self.total)

        for widget in self.corpo.winfo_children():
            widget.destroy()

        inicio = (self.pagina - 1) * self.POR_PAGINA

        for obj in lista[inicio:inicio + self.POR_PAGINA]:
            celulas = self.criar_linha(
                self.corpo,
                "white",
                ALTURA,
                BORDA
            )

            self.preencher(obj, celulas)

        self.desenhar_paginas()

    def desenhar_paginas(self):
        for widget in self.rodape.winfo_children():
            widget.destroy()

        botoes = [("›", self.pagina + 1)]

        botoes += [
            (str(i), i)
            for i in range(self.total, 0, -1)
        ]

        botoes += [("‹", self.pagina - 1)]

        for texto, destino in botoes:
            ativo = (
                destino == self.pagina
                and texto not in ("‹", "›")
            )

            b = tk.Label(
                self.rodape,
                text=texto,
                width=3,
                cursor="hand2",
                bg=AZUL if ativo else "white",
                fg="white" if ativo else TEXTO,
                highlightbackground=BORDA,
                highlightthickness=1
            )

            b.pack(side="right", padx=3)

            b.bind(
                "<Button-1>",
                lambda e, d=destino: self.ir(d)
            )

    def ir(self, pagina):
        self.pagina = max(
            1,
            min(getattr(self, "total", 1), pagina)
        )

        self.atualizar()


class TelaAtividades(TelaTabela):
    CHAVE = "atividades"
    TITULO = "Atividades"
    SUBTITULO = "organize as atividades que acontecerão no luau"
    BOTAO = "+ Nova Atividade"

    COLUNAS = [
        ("Nome", 250),
        ("Horário", 140),
        ("Limite de\nparticipantes", 190),
        ("Status", 170),
        ("Ações", 110)
    ]

    def buscar(self, termo):
        return [
            a
            for a in como_lista(self.dados["atividades"])
            if termo in a.nome.lower()
        ]

    def preencher(self, a, c):
        self.texto(c[0], a.nome)
        self.texto(c[1], pegar(a, "horario"))
        self.texto(c[2], pegar(a, *NOMES_LIMITE))

        status = pegar(a, "status", padrao="Pendente")

        fundo, letra = CORES_STATUS.get(
            status,
            CORES_STATUS["Pendente"]
        )

        self.badge(c[3], status, fundo, letra)
        self.acoes(c[4], a)

        rotulo = c[0].winfo_children()[0]

        rotulo.config(cursor="hand2")

        rotulo.bind(
            "<Button-1>",
            lambda e: self.inscrever(a)
        )

    def inscrever(self, a):
        nome = simpledialog.askstring(
            "Inscrição",
            a.descrever() + "\n\nNome do convidado para inscrever:"
        )

        if not nome:
            return

        achados = [
            c
            for c in como_lista(self.dados["convidados"])
            if c.nome.lower() == nome.strip().lower()
        ]

        if not achados:
            messagebox.showerror(
                "Erro",
                "Convidado não encontrado."
            )

            return

        try:
            Inscricao(achados[0], a).registrar()

            messagebox.showinfo(
                "Inscrição",
                "Inscrição registrada!"
            )

        except EventoError as erro:
            messagebox.showerror("Erro", str(erro))

    def novo(self):
        nome = simpledialog.askstring(
            "Nova atividade",
            "Nome da atividade:"
        )

        horario = simpledialog.askstring(
            "Nova atividade",
            "Horário (ex: 15:00):"
        )

        limite = simpledialog.askinteger(
            "Nova atividade",
            "Limite de participantes:"
        )

        if None in (nome, horario, limite):
            return

        esportiva = messagebox.askyesno(
            "Nova atividade",
            "É uma atividade esportiva?\n(Não = recreativa)"
        )

        tipo = "Esportiva" if esportiva else "Recreativa"

        try:
            self.dados["atividades"].append(
                criar_atividade(tipo, nome, horario, limite)
            )

        except (EventoError, TypeError) as erro:
            messagebox.showerror("Erro", str(erro))

        self.atualizar()

    def editar(self, a):
        nome = simpledialog.askstring(
            "Editar",
            "Nome:",
            initialvalue=a.nome
        )

        horario = simpledialog.askstring(
            "Editar",
            "Horário:",
            initialvalue=pegar(a, "horario", padrao="")
        )

        limite = simpledialog.askinteger(
            "Editar",
            "Limite de participantes:",
            initialvalue=pegar(a, *NOMES_LIMITE, padrao=0)
        )

        if None in (nome, horario, limite):
            return

        try:
            a.nome = nome

            definir(a, ("horario",), horario)
            definir(a, NOMES_LIMITE, limite)

        except (EventoError, AttributeError) as erro:
            messagebox.showerror("Erro", str(erro))

        self.atualizar()

    def excluir(self, a):
        if messagebox.askyesno(
            "Excluir",
            f"Excluir a atividade '{a.nome}'?"
        ):
            self.dados["atividades"].remove(a)
            self.atualizar()


class TelaItens(TelaTabela):
    CHAVE = "itens"
    COR_ICONE = AZUL_ICONE
    ICONE = "🥤"
    TITULO = "Alimentos e Bebidas"
    SUBTITULO = "Controle os alimentos e bebidas do evento."
    BOTAO = "+ Novo item"
    COR_BOTAO = VERDE
    COR_CABECALHO = "#E3E8EF"

    COLUNAS = [
        ("Nome", 300),
        ("Quantidade", 190),
        ("Categoria", 230),
        ("Ações", 140)
    ]

    filtro = "Todos"

    def extra(self, area):
        abas = tk.Frame(area, bg=FUNDO)
        abas.pack(fill="x", pady=(0, 10))

        self.abas = {}

        for nome in ("Todos", "Alimentos", "Bebidas"):
            aba = tk.Label(
                abas,
                text=nome,
                font=(FONTE, 11, "bold"),
                padx=22,
                pady=6,
                cursor="hand2"
            )

            aba.pack(side="left", padx=(0, 10))

            aba.bind(
                "<Button-1>",
                lambda e, n=nome: self.trocar_aba(n)
            )

            self.abas[nome] = aba

        self.pintar_abas()

    def trocar_aba(self, nome):
        self.filtro = nome

        self.pintar_abas()
        self.ir(1)

    def pintar_abas(self):
        for nome, aba in self.abas.items():

            if nome == self.filtro:
                aba.config(bg="#1B7FC4", fg="white")

            else:
                aba.config(bg="#DCE6F2", fg="#2B5C8A")

    def buscar(self, termo):
        categorias = {
            "Todos": ("Alimento", "Bebida"),
            "Alimentos": ("Alimento",),
            "Bebidas": ("Bebida",)
        }

        return self.dados["itens"].buscar_por_nome(
            termo,
            *categorias[self.filtro]
        )

    def preencher(self, item, c):
        self.texto(c[0], item.nome, True)
        self.texto(c[1], item.quantidade)

        fundo, letra = CORES_CATEGORIA[item.categoria]

        self.badge(c[2], item.categoria, fundo, letra)
        self.acoes(c[3], item)

        c[0].winfo_children()[0].bind(
            "<Button-1>",
            lambda e: messagebox.showinfo(
                "Detalhes",
                item.descrever()
            )
        )

    def novo(self):
        nome = simpledialog.askstring(
            "Novo item",
            "Nome do item:"
        )

        quantidade = simpledialog.askinteger(
            "Novo item",
            "Quantidade:"
        )

        if nome is None or quantidade is None:
            return

        bebida = messagebox.askyesno(
            "Novo item",
            "É uma bebida?\n(Não = alimento)"
        )

        try:
            if bebida:
                item = Bebida(nome, quantidade)

            else:
                item = Alimento(nome, quantidade)

            self.dados["itens"].cadastrar(item)

        except EventoError as erro:
            messagebox.showerror("Erro", str(erro))

        self.atualizar()

    def editar(self, item):
        nome = simpledialog.askstring(
            "Editar",
            "Nome:",
            initialvalue=item.nome
        )

        quantidade = simpledialog.askinteger(
            "Editar",
            "Quantidade:",
            initialvalue=item.quantidade
        )

        if nome is None or quantidade is None:
            return

        try:
            item.nome = nome
            item.definir_quantidade(quantidade)

        except EventoError as erro:
            messagebox.showerror("Erro", str(erro))

        self.atualizar()

    def excluir(self, item):
        if messagebox.askyesno(
            "Excluir",
            f"Excluir '{item.nome}'?"
        ):
            self.dados["itens"].excluir(item.nome)
            self.atualizar()


class TelaMateriais(TelaItens):
    CHAVE = "materiais"
    COR_ICONE = VERMELHO
    ICONE = "📅"
    TITULO = "Materiais"
    SUBTITULO = "organize as atividades que acontecerão no luau"
    BOTAO = "+ Nova Atividade"
    COR_BOTAO = ROXO
    COR_CABECALHO = "#D9D9D9"

    def extra(self, area):
        pass

    def buscar(self, termo):
        return self.dados["itens"].buscar_por_nome(
            termo,
            "Material"
        )

    def preencher(self, m, c):
        self.texto(c[0], m.nome)
        self.texto(c[1], m.quantidade)
        self.texto(c[2], m.categoria)

        self.acoes(c[3], m)

    def novo(self):
        nome = simpledialog.askstring(
            "Novo material",
            "Nome do material:"
        )

        quantidade = simpledialog.askinteger(
            "Novo material",
            "Quantidade:"
        )

        if nome is None or quantidade is None:
            return

        try:
            self.dados["itens"].cadastrar(
                Material(nome, quantidade)
            )

        except EventoError as erro:
            messagebox.showerror("Erro", str(erro))

        self.atualizar()


class TelaResumo(tk.Frame):
    def __init__(self, janela, dados, navegar):
        super().__init__(janela, bg=FUNDO)

        self.dados = dados

        criar_sidebar(self, "resumo", navegar)

        area = tk.Frame(self, bg=FUNDO)

        area.pack(
            side="left",
            fill="both",
            expand=True,
            padx=34,
            pady=26
        )

        cabecalho(
            area,
            AZUL_ICONE,
            "📋",
            "Resumo do luau",
            "Confira como está a organização do evento"
        )

        grade = tk.Frame(area, bg=FUNDO)
        grade.pack(expand=True)

        cards = [
            (
                "convidados",
                "Convidados",
                "Cadastrados",
                "#FADADD",
                VERMELHO,
                "👥"
            ),
            (
                "atividades",
                "Atividades",
                "Cadastradas",
                "#FDE9C4",
                LARANJA,
                "📅"
            ),
            (
                "comida",
                "Comida e Bebida",
                "Itens cadastrados",
                "#CDEBD6",
                VERDE,
                "🍴"
            ),
            (
                "materiais",
                "Materiais",
                "Itens cadastrados",
                "#DDD6F5",
                ROXO,
                "📦"
            )
        ]

        self.numeros = {}

        for i, (
            chave,
            titulo,
            rodape,
            fundo,
            cor,
            emoji
        ) in enumerate(cards):

            card = tk.Frame(
                grade,
                bg=fundo,
                width=270,
                height=190
            )

            card.grid(
                row=i // 2,
                column=i % 2,
                padx=45,
                pady=20
            )

            card.pack_propagate(False)

            bolinha(
                card,
                cor,
                emoji,
                46,
                fundo
            ).pack(pady=(15, 3))

            tk.Label(
                card,
                text=titulo,
                bg=fundo,
                fg=TEXTO,
                font=("Arial", 13, "bold")
            ).pack()

            self.numeros[chave] = tk.Label(
                card,
                text="0",
                bg=fundo,
                fg=TEXTO,
                font=("Arial", 26, "bold")
            )

            self.numeros[chave].pack(expand=True)

            tk.Label(
                card,
                text=rodape,
                bg=fundo,
                fg="#4A5568",
                font=(FONTE, 13)
            ).pack(side="bottom", pady=(0, 15))

    def atualizar(self):
        resumo = self.dados["itens"].resumo()

        valores = {
            "convidados": len(
                como_lista(self.dados["convidados"])
            ),
            "atividades": len(
                como_lista(self.dados["atividades"])
            ),
            "comida": resumo["comida_e_bebida"],
            "materiais": resumo["materiais"]
        }

        for chave, valor in valores.items():
            self.numeros[chave].config(text=str(valor))


TELAS = [
    ("atividades", TelaAtividades),
    ("itens", TelaItens),
    ("materiais", TelaMateriais),
    ("resumo", TelaResumo)
]


if __name__ == "__main__":

    try:
        from luau.pessoas.convidado import Convidado

    except ImportError:

        class Convidado:
            def __init__(self, nome):
                self.nome = nome

    itens = GerenciadorItens()

    itens.cadastrar(Alimento("Hambúrguer", 50))
    itens.cadastrar(Bebida("Refrigerante", 30))
    itens.cadastrar(Bebida("Água", 50))
    itens.cadastrar(Alimento("Frutas", 20))
    itens.cadastrar(Alimento("Salgadinhos", 40))
    itens.cadastrar(Material("Caixa de som", 2))

    atividades = []

    for nome, hora, tipo, status in [
        ("Vôlei de Praia", "15:00", "Esportiva", "Confirmado"),
        ("Caça ao Tesouro", "16:00", "Recreativa", "Confirmado"),
        ("Aula de Dança", "17:00", "Recreativa", "Pendente"),
        ("Futebol de Areia", "18:00", "Esportiva", "Confirmado"),
        ("Karaokê", "20:00", "Recreativa", "Pendente")
    ]:

        atividade = criar_atividade(
            tipo,
            nome,
            hora,
            20
        )

        try:
            atividade.status = status

        except AttributeError:
            pass

        atividades.append(atividade)

    dados = {
        "itens": itens,
        "atividades": atividades,
        "convidados": [
            Convidado("Ana Silva"),
            Convidado("Bruno Santos")
        ]
    }

    janela = tk.Tk()

    janela.title("Luau")
    janela.geometry("1150x700")
    janela.resizable(False, False)

    telas = {}

    def navegar(destino):
        if destino in telas:
            telas[destino].atualizar()
            telas[destino].tkraise()

        elif destino == "sair":
            janela.destroy()

    for chave, classe in TELAS:
        telas[chave] = classe(
            janela,
            dados,
            navegar
        )

        telas[chave].place(
            relwidth=1,
            relheight=1
        )

    navegar("atividades")

    janela.mainloop()