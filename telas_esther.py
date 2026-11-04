
import tkinter as tk
from tkinter import ttk, messagebox
from tela_julie import TelaPessoas


# CORES DO SISTEMA
NAVY = "#102D4B"
NAVY_DARK = "#0B223B"
BLUE = "#1C5687"
CORAL = "#F05B70"
GOLD = "#F5A623"
GREEN = "#2DA77A"
PURPLE = "#7150C8"
CYAN = "#1597B5"
BG = "#F4F6F9"
WHITE = "#FFFFFF"
TEXT = "#152B43"
MUTED = "#718096"
BORDER = "#E2E7ED"

FONT = "Segoe UI"


class LuauApp(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("Luau - Organização de Eventos")
        self.geometry("1250x750")
        self.minsize(1000, 650)
        self.configure(bg=BG)

        # DADOS DO SISTEMA

        self.atividades = [
            ["Vôlei de Praia", "15:00", "20", "Confirmada"],
            ["Caça ao Tesouro", "16:00", "15", "Confirmada"],
            ["Aula de Dança", "17:00", "25", "Pendente"],
            ["Futebol de Areia", "18:00", "22", "Confirmada"],
            ["Karaokê", "20:00", "30", "Pendente"]
        ]

        self.inscricoes = [
            ["Ana Silva", "Vôlei de Praia"],
            ["Bruno Santos", "Caça ao Tesouro"],
            ["Carla Souza", "Aula de Dança"]
        ]

        self.itens = [
            ["Hambúrguer", "50", "Alimento"],
            ["Refrigerante", "30", "Bebida"],
            ["Água", "50", "Bebida"],
            ["Frutas", "20", "Alimento"],
            ["Salgadinhos", "40", "Alimento"]
        ]

        self.materiais = [
            ["Mesas", "10", "Estrutura"],
            ["Cadeiras", "50", "Estrutura"],
            ["Decoração", "1", "Decoração"],
            ["Caixas Térmicas", "5", "Equipamento"],
            ["Iluminação", "2", "Equipamento"]
        ]

        # DADOS COMPARTILHADOS COM A INTERFACE DA JULIE

        self.dados_pessoas = {
            "convidados": [],
            "organizadores": [],
            "atividades": self.atividades,
            "itens": self.itens
        }

        self.botoes_menu = {}

        # MENU LATERAL

        self.sidebar = tk.Frame(
            self,
            bg=NAVY_DARK,
            width=205
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # ÁREA PRINCIPAL

        self.main = tk.Frame(self, bg=BG)
        self.main.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.criar_menu()
        self.mostrar_tela("Início")

    # MENU LATERAL

    def criar_menu(self):

        logo = tk.Frame(self.sidebar, bg=NAVY_DARK)
        logo.pack(fill="x", padx=18, pady=(25, 35))

        tk.Label(
            logo,
            text="🌺",
            bg=NAVY_DARK,
            fg=CORAL,
            font=(FONT, 23)
        ).pack(side="left")

        tk.Label(
            logo,
            text="Luau",
            bg=NAVY_DARK,
            fg=WHITE,
            font=(FONT, 19, "bold")
        ).pack(side="left", padx=8)

        opcoes = [
            ("Início", "⌂"),
            ("Convidados", "♧"),
            ("Organizadores", "♙"),
            ("Atividades", "▦"),
            ("Inscrições", "♧"),
            ("Alimentos e Bebidas", "♜"),
            ("Materiais", "⬡"),
            ("Resumo", "▤")
        ]

        for nome, icone in opcoes:

            botao = tk.Button(
                self.sidebar,
                text=f"  {icone}   {nome}",
                anchor="w",
                bd=0,
                bg=NAVY_DARK,
                fg=WHITE,
                activebackground=BLUE,
                activeforeground=WHITE,
                font=(FONT, 10),
                padx=12,
                pady=12,
                cursor="hand2",
                command=lambda n=nome: self.mostrar_tela(n)
            )

            botao.pack(fill="x", padx=12, pady=3)
            self.botoes_menu[nome] = botao

        rodape = tk.Frame(self.sidebar, bg=NAVY_DARK)
        rodape.pack(side="bottom", fill="x", padx=20, pady=20)

        tk.Label(
            rodape,
            text="⚙  Organização do Luau",
            bg=NAVY_DARK,
            fg="#C2D0DF",
            font=(FONT, 9)
        ).pack(anchor="w", pady=5)

        tk.Button(
            rodape,
            text="⇥  Sair",
            command=self.destroy,
            bg=NAVY_DARK,
            fg="#C2D0DF",
            activebackground=NAVY_DARK,
            activeforeground=WHITE,
            relief="flat",
            bd=0,
            anchor="w",
            font=(FONT, 9),
            cursor="hand2"
        ).pack(fill="x", pady=5)

    # NAVEGAÇÃO

    def limpar_tela(self):

        for widget in self.main.winfo_children():
            widget.destroy()

    def mostrar_tela(self, nome):

        for pagina, botao in self.botoes_menu.items():

            if pagina == nome:
                botao.configure(bg=BLUE)
            else:
                botao.configure(bg=NAVY_DARK)

        self.limpar_tela()

        telas = {
            "Início": self.tela_inicio,
            "Convidados": lambda: self.mostrar_pessoas("convidado"),
            "Organizadores": lambda: self.mostrar_pessoas("organizador"),
            "Atividades": self.tela_atividades,
            "Inscrições": self.tela_inscricoes,
            "Alimentos e Bebidas": self.tela_itens,
            "Materiais": self.tela_materiais,
            "Resumo": self.tela_resumo
        }

        if nome in telas:
            telas[nome]()

    # INTEGRAÇÃO COM A TELA DA JULIE

    def mostrar_pessoas(self, tipo):

        tela = TelaPessoas(
            self.main,
            self.dados_pessoas,
            self.navegar_integrado,
            tipo
        )

        tela.pack(fill="both", expand=True)

    def navegar_integrado(self, pagina):

        paginas = {
            "inicio": "Início",
            "convidados": "Convidados",
            "organizadores": "Organizadores",
            "atividades": "Atividades",
            "itens": "Alimentos e Bebidas",
            "materiais": "Materiais",
            "resumo": "Resumo"
        }

        if pagina in paginas:
            self.mostrar_tela(paginas[pagina])

    # CABEÇALHO DAS TELAS

    def cabecalho(
        self, titulo, descricao, icone,
        cor=CORAL, acao=None
    ):

        topo = tk.Frame(self.main, bg=BG)
        topo.pack(fill="x", padx=35, pady=(28, 20))

        tk.Label(
            topo,
            text=icone,
            bg=cor,
            fg=WHITE,
            font=(FONT, 19, "bold"),
            width=3,
            height=1
        ).pack(side="left", padx=(0, 15), ipady=5)

        textos = tk.Frame(topo, bg=BG)
        textos.pack(side="left", fill="x", expand=True)

        tk.Label(
            textos,
            text=titulo,
            bg=BG,
            fg=TEXT,
            font=(FONT, 21, "bold")
        ).pack(anchor="w")

        tk.Label(
            textos,
            text=descricao,
            bg=BG,
            fg=MUTED,
            font=(FONT, 9)
        ).pack(anchor="w", pady=(3, 0))

        if acao:

            tk.Button(
                topo,
                text=acao[0],
                command=acao[1],
                bg=CORAL,
                fg=WHITE,
                activebackground="#D94B60",
                bd=0,
                cursor="hand2",
                font=(FONT, 9, "bold"),
                padx=16,
                pady=10
            ).pack(side="right")

    # CARD DE CONTEÚDO

    def criar_card(self, parent):

        card = tk.Frame(
            parent,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1
        )
        card.pack(fill="both", expand=True)

        conteudo = tk.Frame(card, bg=WHITE)
        conteudo.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=18
        )

        return conteudo

    # PESQUISA

    def pesquisa(self, parent):

        campo = tk.Entry(
            parent,
            font=(FONT, 10),
            bg=WHITE,
            fg=TEXT,
            relief="solid",
            bd=1
        )

        campo.pack(fill="x", pady=(0, 15), ipady=8, padx=2)
        campo.insert(0, "Buscar por nome...")

        campo.bind(
            "<FocusIn>",
            lambda e: campo.delete(0, "end")
            if campo.get() == "Buscar por nome..." else None
        )

        return campo

    # TABELAS

    def criar_tabela(self, parent, colunas, dados):

        estilo = ttk.Style()
        estilo.theme_use("clam")

        estilo.configure(
            "Luau.Treeview",
            background=WHITE,
            foreground=TEXT,
            fieldbackground=WHITE,
            rowheight=36,
            font=(FONT, 9),
            borderwidth=0
        )

        estilo.configure(
            "Luau.Treeview.Heading",
            background="#F0F3F7",
            foreground=NAVY,
            font=(FONT, 9, "bold"),
            relief="flat",
            padding=9
        )

        tabela = ttk.Treeview(
            parent,
            columns=colunas,
            show="headings",
            style="Luau.Treeview"
        )

        for coluna in colunas:
            tabela.heading(coluna, text=coluna)
            tabela.column(coluna, width=160, anchor="w")

        for dado in dados:
            tabela.insert("", "end", values=dado)

        tabela.pack(fill="both", expand=True)

        return tabela

    def filtrar_tabela(self, tabela, consulta, dados):

        for item in tabela.get_children():
            tabela.delete(item)

        consulta = consulta.lower().strip()

        for dado in dados:

            texto = " ".join(map(str, dado)).lower()

            if consulta in texto:
                tabela.insert("", "end", values=dado)

    # TELA INICIAL

    def tela_inicio(self):

        banner = tk.Frame(
            self.main,
            bg=NAVY,
            height=190
        )
        banner.pack(fill="x", padx=28, pady=(22, 20))
        banner.pack_propagate(False)

        tk.Label(
            banner,
            text="🌴       🌺",
            bg=NAVY,
            fg="#F8A58E",
            font=(FONT, 25)
        ).pack(pady=(15, 0))

        tk.Label(
            banner,
            text="Organização do",
            bg=NAVY,
            fg=WHITE,
            font=(FONT, 13)
        ).pack()

        tk.Label(
            banner,
            text="Luau",
            bg=NAVY,
            fg=WHITE,
            font=("Segoe Script", 37, "italic", "bold")
        ).pack()

        tk.Label(
            banner,
            text="Planeje, organize e aproveite cada momento!",
            bg=NAVY,
            fg="#F7D9D2",
            font=(FONT, 10)
        ).pack()

        grade = tk.Frame(self.main, bg=BG)
        grade.pack(fill="both", expand=True, padx=28, pady=(0, 25))

        cartoes = [
            ("Convidados", "Gerencie os convidados do evento.",
             CORAL, "#FCE9EC", "♧"),
            ("Organizadores", "Cadastre os responsáveis pelo luau.",
             PURPLE, "#EEE9FA", "♙"),
            ("Atividades", "Organize as atividades do evento.",
             CORAL, "#FCE9EC", "▦"),
            ("Inscrições", "Gerencie as inscrições nas atividades.",
             GOLD, "#FFF3D9", "♧"),
            ("Alimentos e Bebidas", "Controle os alimentos e bebidas.",
             GREEN, "#E1F4EC", "♜"),
            ("Materiais", "Gerencie os materiais necessários.",
             PURPLE, "#EEE9FA", "⬡"),
            ("Resumo", "Veja um panorama geral do seu luau.",
             CYAN, "#E2F4F8", "▤")
        ]

        for i, item in enumerate(cartoes):

            nome, descricao, cor, fundo, icone = item

            linha = i // 2
            coluna = i % 2

            quadro = tk.Frame(
                grade,
                bg=fundo,
                highlightbackground=BORDER,
                highlightthickness=1
            )

            quadro.grid(
                row=linha,
                column=coluna,
                sticky="nsew",
                padx=8,
                pady=8
            )

            tk.Label(
                quadro,
                text=icone,
                bg=cor,
                fg=WHITE,
                font=(FONT, 20, "bold"),
                width=3,
                height=1
            ).pack(anchor="w", padx=18, pady=(16, 10))

            tk.Label(
                quadro,
                text=nome,
                bg=fundo,
                fg=TEXT,
                font=(FONT, 13, "bold")
            ).pack(anchor="w", padx=18)

            tk.Label(
                quadro,
                text=descricao,
                bg=fundo,
                fg="#536477",
                font=(FONT, 9)
            ).pack(anchor="w", padx=18, pady=7)

            tk.Button(
                quadro,
                text="Abrir  →",
                bg=cor,
                fg=WHITE,
                bd=0,
                cursor="hand2",
                command=lambda n=nome: self.mostrar_tela(n),
                font=(FONT, 9, "bold"),
                padx=12,
                pady=7
            ).pack(anchor="e", padx=18, pady=(0, 15))

        grade.grid_columnconfigure(0, weight=1)
        grade.grid_columnconfigure(1, weight=1)

        for linha in range(4):
            grade.grid_rowconfigure(linha, weight=1)

    # FORMULÁRIO DE CADASTRO

    def formulario(self, titulo, campos):

        janela = tk.Toplevel(self)
        janela.title(titulo)
        janela.geometry("390x430")
        janela.configure(bg=WHITE)
        janela.resizable(False, False)
        janela.transient(self)
        janela.grab_set()

        tk.Label(
            janela,
            text=titulo,
            bg=WHITE,
            fg=NAVY,
            font=(FONT, 16, "bold")
        ).pack(anchor="w", padx=22, pady=20)

        entradas = []

        for nome, valor_padrao in campos:

            tk.Label(
                janela,
                text=nome,
                bg=WHITE,
                fg=MUTED,
                font=(FONT, 9, "bold")
            ).pack(anchor="w", padx=22)

            entrada = tk.Entry(
                janela,
                font=(FONT, 10),
                relief="solid",
                bd=1
            )

            entrada.pack(
                fill="x",
                padx=22,
                pady=(4, 12),
                ipady=5
            )

            entrada.insert(0, valor_padrao)
            entradas.append(entrada)

        resultado = {"dados": None}

        def salvar():

            resultado["dados"] = [
                entrada.get().strip()
                for entrada in entradas
            ]

            janela.destroy()

        tk.Button(
            janela,
            text="Salvar cadastro",
            command=salvar,
            bg=CORAL,
            fg=WHITE,
            bd=0,
            font=(FONT, 10, "bold"),
            padx=20,
            pady=10
        ).pack(anchor="e", padx=22, pady=15)

        self.wait_window(janela)

        return resultado["dados"]

    # EXCLUIR REGISTRO

    def excluir(self, tabela, lista, pagina):

        selecionado = tabela.selection()

        if not selecionado:
            messagebox.showwarning(
                "Atenção",
                "Selecione um registro para excluir."
            )
            return

        valores = list(
            tabela.item(selecionado[0], "values")
        )

        if messagebox.askyesno(
            "Confirmar exclusão",
            "Deseja realmente excluir este registro?"
        ):

            if valores in lista:
                lista.remove(valores)

            self.mostrar_tela(pagina)

    # ATIVIDADES

    def tela_atividades(self):

        self.cabecalho(
            "Atividades",
            "Organize as atividades que acontecerão no luau.",
            "▦",
            CORAL,
            ("＋ Nova Atividade", self.adicionar_atividade)
        )

        area = tk.Frame(self.main, bg=BG)
        area.pack(fill="both", expand=True, padx=35, pady=(0, 28))

        conteudo = self.criar_card(area)
        pesquisa = self.pesquisa(conteudo)

        tabela = self.criar_tabela(
            conteudo,
            ("Nome", "Horário", "Limite de participantes", "Status"),
            self.atividades
        )

        pesquisa.bind(
            "<KeyRelease>",
            lambda e: self.filtrar_tabela(
                tabela, pesquisa.get(), self.atividades
            )
        )

        tk.Button(
            conteudo,
            text="Excluir selecionada",
            command=lambda: self.excluir(
                tabela, self.atividades, "Atividades"
            ),
            bg="#FCE9EC",
            fg=CORAL,
            bd=0,
            font=(FONT, 9, "bold"),
            padx=12,
            pady=8
        ).pack(anchor="e", pady=12)

    def adicionar_atividade(self):

        dados = self.formulario(
            "Nova Atividade",
            [
                ("Nome da atividade", ""),
                ("Horário", "15:00"),
                ("Limite de participantes", "20"),
                ("Status", "Pendente")
            ]
        )

        if dados is None:
            return

        if not dados[0] or not dados[1] or not dados[2].isdigit():
            messagebox.showwarning(
                "Atenção",
                "Preencha os campos corretamente."
            )
            return

        self.atividades.append(dados)
        self.mostrar_tela("Atividades")

    # INSCRIÇÕES

    def tela_inscricoes(self):

        self.cabecalho(
            "Inscrições",
            "Gerencie as inscrições nas atividades do luau.",
            "♧",
            GOLD,
            ("＋ Nova Inscrição", self.adicionar_inscricao)
        )

        area = tk.Frame(self.main, bg=BG)
        area.pack(fill="both", expand=True, padx=35, pady=(0, 28))

        conteudo = self.criar_card(area)
        pesquisa = self.pesquisa(conteudo)

        tabela = self.criar_tabela(
            conteudo,
            ("Participante", "Atividade"),
            self.inscricoes
        )

        pesquisa.bind(
            "<KeyRelease>",
            lambda e: self.filtrar_tabela(
                tabela, pesquisa.get(), self.inscricoes
            )
        )

        tk.Button(
            conteudo,
            text="Excluir selecionada",
            command=lambda: self.excluir(
                tabela, self.inscricoes, "Inscrições"
            ),
            bg="#FCE9EC",
            fg=CORAL,
            bd=0,
            font=(FONT, 9, "bold"),
            padx=12,
            pady=8
        ).pack(anchor="e", pady=12)

    def adicionar_inscricao(self):

        dados = self.formulario(
            "Nova Inscrição",
            [
                ("Nome do participante", ""),
                ("Atividade", "")
            ]
        )

        if dados is None:
            return

        if not dados[0] or not dados[1]:
            messagebox.showwarning(
                "Atenção",
                "Preencha todos os campos."
            )
            return

        self.inscricoes.append(dados)
        self.mostrar_tela("Inscrições")

    # ALIMENTOS E BEBIDAS

    def tela_itens(self):

        self.cabecalho(
            "Alimentos e Bebidas",
            "Controle os alimentos e bebidas do evento.",
            "♜",
            GREEN,
            ("＋ Novo Item", self.adicionar_item)
        )

        area = tk.Frame(self.main, bg=BG)
        area.pack(fill="both", expand=True, padx=35, pady=(0, 28))

        conteudo = self.criar_card(area)

        filtro = tk.StringVar(value="Todos")

        filtros = tk.Frame(conteudo, bg=WHITE)
        filtros.pack(fill="x", pady=(0, 12))

        for nome in ["Todos", "Alimento", "Bebida"]:

            tk.Radiobutton(
                filtros,
                text=nome,
                variable=filtro,
                value=nome,
                command=lambda: atualizar(),
                bg=WHITE,
                fg=NAVY,
                selectcolor="#EAF2F9",
                font=(FONT, 9)
            ).pack(side="left", padx=8)

        pesquisa = self.pesquisa(conteudo)

        area_tabela = tk.Frame(conteudo, bg=WHITE)
        area_tabela.pack(fill="both", expand=True)

        def atualizar():

            for widget in area_tabela.winfo_children():
                widget.destroy()

            dados = [
                item for item in self.itens
                if filtro.get() == "Todos"
                or item[2] == filtro.get()
            ]

            tabela = self.criar_tabela(
                area_tabela,
                ("Nome", "Quantidade", "Categoria"),
                dados
            )

            pesquisa.bind(
                "<KeyRelease>",
                lambda e: self.filtrar_tabela(
                    tabela, pesquisa.get(), dados
                )
            )

            self.tabela_itens = tabela

        atualizar()

        tk.Button(
            conteudo,
            text="Excluir selecionado",
            command=lambda: self.excluir(
                self.tabela_itens,
                self.itens,
                "Alimentos e Bebidas"
            ),
            bg="#FCE9EC",
            fg=CORAL,
            bd=0,
            font=(FONT, 9, "bold"),
            padx=12,
            pady=8
        ).pack(anchor="e", pady=12)

    def adicionar_item(self):

        dados = self.formulario(
            "Novo Item",
            [
                ("Nome", ""),
                ("Quantidade", "1"),
                ("Categoria (Alimento ou Bebida)", "Alimento")
            ]
        )

        if dados is None:
            return

        if (
            not dados[0]
            or not dados[1].isdigit()
            or dados[2] not in ["Alimento", "Bebida"]
        ):
            messagebox.showwarning(
                "Atenção",
                "Informe nome, quantidade numérica e categoria Alimento ou Bebida."
            )
            return

        self.itens.append(dados)
        self.mostrar_tela("Alimentos e Bebidas")

    # MATERIAIS

    def tela_materiais(self):

        self.cabecalho(
            "Materiais",
            "Gerencie os materiais necessários para o evento.",
            "⬡",
            PURPLE,
            ("＋ Novo Material", self.adicionar_material)
        )

        area = tk.Frame(self.main, bg=BG)
        area.pack(fill="both", expand=True, padx=35, pady=(0, 28))

        conteudo = self.criar_card(area)
        pesquisa = self.pesquisa(conteudo)

        tabela = self.criar_tabela(
            conteudo,
            ("Nome", "Quantidade", "Categoria"),
            self.materiais
        )

        pesquisa.bind(
            "<KeyRelease>",
            lambda e: self.filtrar_tabela(
                tabela, pesquisa.get(), self.materiais
            )
        )

        tk.Button(
            conteudo,
            text="Excluir selecionado",
            command=lambda: self.excluir(
                tabela, self.materiais, "Materiais"
            ),
            bg="#FCE9EC",
            fg=CORAL,
            bd=0,
            font=(FONT, 9, "bold"),
            padx=12,
            pady=8
        ).pack(anchor="e", pady=12)

    def adicionar_material(self):

        dados = self.formulario(
            "Novo Material",
            [
                ("Nome", ""),
                ("Quantidade", "1"),
                ("Categoria", "Estrutura")
            ]
        )

        if dados is None:
            return

        if not dados[0] or not dados[1].isdigit() or not dados[2]:
            messagebox.showwarning(
                "Atenção",
                "Preencha todos os campos corretamente."
            )
            return

        self.materiais.append(dados)
        self.mostrar_tela("Materiais")

    # RESUMO

    def tela_resumo(self):

        self.cabecalho(
            "Resumo do Luau",
            "Confira como está a organização do evento.",
            "▤",
            CYAN
        )

        area = tk.Frame(self.main, bg=BG)
        area.pack(fill="both", expand=True, padx=35, pady=(0, 28))

        cartoes = tk.Frame(area, bg=BG)
        cartoes.pack(fill="x", pady=(0, 18))

        informacoes = [
            ("Convidados", len(self.dados_pessoas["convidados"]), "#FCE9EC", CORAL),
            ("Organizadores", len(self.dados_pessoas["organizadores"]), "#EEE9FA", PURPLE),
            ("Atividades", len(self.atividades), "#FFF3D9", GOLD),
            ("Inscrições", len(self.inscricoes), "#E2F4F8", CYAN),
            ("Alimentos e Bebidas", len(self.itens), "#E1F4EC", GREEN),
            ("Materiais", len(self.materiais), "#EEE9FA", PURPLE)
        ]

        for titulo, quantidade, fundo, cor in informacoes:

            quadro = tk.Frame(
                cartoes,
                bg=fundo,
                highlightbackground=BORDER,
                highlightthickness=1
            )

            quadro.pack(
                side="left",
                fill="both",
                expand=True,
                padx=4
            )

            tk.Label(
                quadro,
                text=titulo,
                bg=fundo,
                fg=TEXT,
                font=(FONT, 8, "bold"),
                wraplength=115
            ).pack(anchor="w", padx=10, pady=(15, 5))

            tk.Label(
                quadro,
                text=str(quantidade),
                bg=fundo,
                fg=cor,
                font=(FONT, 25, "bold")
            ).pack(anchor="w", padx=10)

            tk.Label(
                quadro,
                text="cadastrados",
                bg=fundo,
                fg=MUTED,
                font=(FONT, 8)
            ).pack(anchor="w", padx=10, pady=(0, 15))

        painel = tk.Frame(
            area,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        painel.pack(fill="both", expand=True)

        tk.Label(
            painel,
            text="Visão geral do evento",
            bg=WHITE,
            fg=TEXT,
            font=(FONT, 14, "bold")
        ).pack(anchor="w", padx=22, pady=(20, 12))

        total_itens = sum(
            int(item[1]) for item in self.itens
        )

        total_materiais = sum(
            int(item[1]) for item in self.materiais
        )

        confirmadas = sum(
            1 for atividade in self.atividades
            if atividade[3].lower() == "confirmada"
        )

        resumo = [
            f"• {len(self.dados_pessoas['convidados'])} convidados cadastrados",
            f"• {len(self.dados_pessoas['organizadores'])} organizadores cadastrados",
            f"• {len(self.atividades)} atividades cadastradas",
            f"• {len(self.inscricoes)} inscrições registradas",
            f"• {total_itens} unidades de alimentos e bebidas",
            f"• {total_materiais} unidades de materiais",
            f"• {confirmadas} atividades confirmadas"
        ]

        for linha in resumo:

            tk.Label(
                painel,
                text=linha,
                bg=WHITE,
                fg="#536477",
                font=(FONT, 10)
            ).pack(anchor="w", padx=25, pady=8)


# EXECUÇÃO DO SISTEMA

if __name__ == "__main__":

    sistema = LuauApp()
    sistema.mainloop()
