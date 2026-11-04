
import tkinter as tk
from tkinter import messagebox


AZUL = "#12294A"
AZUL_ATIVO = "#1E4A8C"
FUNDO = "#FAF8F6"
TEXTO = "#1B2433"
BORDA = "#D5D8DE"
ROXO = "#5B3FC8"
VERMELHO = "#E8554E"
VERDE = "#2F9E6E"
FONTE = "Georgia"


def nome_objeto(obj):
    return str(getattr(obj, "nome", ""))


def telefone_objeto(obj):
    return str(getattr(obj, "telefone", ""))


class PessoaTemporaria:

    def __init__(self, nome, telefone, tipo="convidado"):
        self.nome = nome
        self.telefone = telefone
        self.tipo = tipo


def criar_pessoa(tipo, nome, telefone):
    return PessoaTemporaria(nome, telefone, tipo)


class TelaPessoas(tk.Frame):

    def __init__(self, master, dados, navegar, tipo):
        super().__init__(master, bg=FUNDO)

        self.dados = dados
        self.navegar = navegar
        self.tipo = tipo

        self.chave = (
            "convidados"
            if tipo == "convidado"
            else "organizadores"
        )

        self.titulo = (
            "Convidados"
            if tipo == "convidado"
            else "Organizadores"
        )

        self.cor = VERMELHO if tipo == "convidado" else ROXO

        self.pagina = 1
        self.por_pagina = 7

        self._montar()
        self.atualizar()

    def _montar(self):

        area = tk.Frame(self, bg=FUNDO)
        area.pack(fill="both", expand=True, padx=34, pady=27)

        topo = tk.Frame(area, bg=FUNDO)
        topo.pack(fill="x", pady=(0, 22))

        tk.Label(
            topo,
            text="●",
            fg=self.cor,
            bg=FUNDO,
            font=("Arial", 25)
        ).pack(side="left", padx=(0, 12))

        bloco = tk.Frame(topo, bg=FUNDO)
        bloco.pack(side="left")

        tk.Label(
            bloco,
            text=self.titulo,
            bg=FUNDO,
            fg=TEXTO,
            font=(FONTE, 23, "bold")
        ).pack(anchor="w")

        tk.Label(
            bloco,
            text=f"Gerencie os {self.titulo.lower()} do evento",
            bg=FUNDO,
            fg="#667085",
            font=(FONTE, 10)
        ).pack(anchor="w", pady=(4, 0))

        rotulo = (
            "convidado"
            if self.tipo == "convidado"
            else "organizador"
        )

        tk.Button(
            topo,
            text=f"＋ Novo {rotulo}",
            bg=self.cor,
            fg="white",
            activebackground=self.cor,
            activeforeground="white",
            relief="flat",
            font=("Arial", 10, "bold"),
            padx=16,
            pady=11,
            command=self.novo
        ).pack(side="right", anchor="center")

        busca = tk.Frame(
            area,
            bg="white",
            highlightbackground=BORDA,
            highlightthickness=1
        )
        busca.pack(fill="x", pady=(0, 16))

        tk.Label(
            busca,
            text="⌕",
            bg="white",
            fg="#667085",
            font=("Arial", 15)
        ).pack(side="left", padx=12)

        self.entrada_busca = tk.Entry(
            busca,
            bd=0,
            bg="white",
            fg=TEXTO,
            font=("Arial", 11)
        )

        self.entrada_busca.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=12,
            padx=(0, 10)
        )

        self.entrada_busca.insert(
            0,
            "Pesquisar por nome ou telefone..."
        )

        self.entrada_busca.bind(
            "<FocusIn>",
            self._limpar_placeholder
        )

        self.entrada_busca.bind(
            "<KeyRelease>",
            lambda _e: self.atualizar()
        )

        self.tabela = tk.Frame(area, bg=FUNDO)
        self.tabela.pack(fill="both", expand=True)

        self.rodape = tk.Frame(area, bg=FUNDO)
        self.rodape.pack(fill="x", pady=(12, 0))

    def _limpar_placeholder(self, evento):

        if self.entrada_busca.get() == "Pesquisar por nome ou telefone...":
            self.entrada_busca.delete(0, "end")

    def _lista(self):
        return self.dados.setdefault(self.chave, [])

    def atualizar(self):

        for widget in self.tabela.winfo_children():
            widget.destroy()

        termo = self.entrada_busca.get().strip().lower()

        if termo == "pesquisar por nome ou telefone...":
            termo = ""

        filtrados = [
            pessoa
            for pessoa in self._lista()
            if termo in nome_objeto(pessoa).lower()
            or termo in telefone_objeto(pessoa).lower()
        ]

        total_paginas = max(
            1,
            (len(filtrados) + self.por_pagina - 1)
            // self.por_pagina
        )

        self.pagina = min(self.pagina, total_paginas)

        inicio = (self.pagina - 1) * self.por_pagina

        pagina = filtrados[
            inicio:inicio + self.por_pagina
        ]

        cab = tk.Frame(self.tabela, bg="#D9D9D9")
        cab.pack(fill="x")

        for texto in ["NOME", "TELEFONE", "AÇÕES"]:

            tk.Label(
                cab,
                text=texto,
                bg="#D9D9D9",
                fg=TEXTO,
                font=("Arial", 9, "bold"),
                anchor="w",
                padx=15,
                pady=15
            ).pack(side="left", fill="x", expand=True)

        if not pagina:

            tk.Label(
                self.tabela,
                text="Nenhum registro encontrado.",
                bg="white",
                fg="#667085",
                font=(FONTE, 12),
                pady=35
            ).pack(fill="x")

        for pessoa in pagina:

            linha = tk.Frame(
                self.tabela,
                bg="white",
                highlightbackground=BORDA,
                highlightthickness=1
            )
            linha.pack(fill="x", pady=2)

            tk.Label(
                linha,
                text=nome_objeto(pessoa),
                bg="white",
                fg=TEXTO,
                font=("Arial", 10),
                anchor="w",
                padx=15,
                pady=16
            ).pack(side="left", fill="x", expand=True)

            tk.Label(
                linha,
                text=telefone_objeto(pessoa),
                bg="white",
                fg=TEXTO,
                font=("Arial", 10),
                anchor="w",
                padx=15,
                pady=16
            ).pack(side="left", fill="x", expand=True)

            acoes = tk.Frame(linha, bg="white")
            acoes.pack(side="left", fill="x", expand=True)

            tk.Button(
                acoes,
                text="Editar",
                relief="flat",
                bg="#E8E2FA",
                fg=ROXO,
                padx=10,
                command=lambda p=pessoa: self.editar(p)
            ).pack(side="left", padx=5, pady=7)

            tk.Button(
                acoes,
                text="Excluir",
                relief="flat",
                bg="#FCE4E2",
                fg=VERMELHO,
                padx=10,
                command=lambda p=pessoa: self.excluir(p)
            ).pack(side="left", padx=5, pady=7)

        for widget in self.rodape.winfo_children():
            widget.destroy()

        tk.Label(
            self.rodape,
            text=f"{len(filtrados)} registro(s)",
            bg=FUNDO,
            fg="#667085"
        ).pack(side="left")

        tk.Button(
            self.rodape,
            text="‹ Anterior",
            state="normal" if self.pagina > 1 else "disabled",
            command=lambda: self._mudar_pagina(-1),
            relief="flat",
            bg="white",
            padx=12,
            pady=7
        ).pack(side="right", padx=4)

        tk.Label(
            self.rodape,
            text=f"Página {self.pagina} de {total_paginas}",
            bg=FUNDO,
            fg=TEXTO
        ).pack(side="right", padx=10)

        tk.Button(
            self.rodape,
            text="Próxima ›",
            state="normal" if self.pagina < total_paginas else "disabled",
            command=lambda: self._mudar_pagina(1),
            relief="flat",
            bg="white",
            padx=12,
            pady=7
        ).pack(side="right", padx=4)

    def _mudar_pagina(self, passo):

        self.pagina += passo
        self.atualizar()

    def _formulario(self, titulo, pessoa=None):

        janela = tk.Toplevel(self)
        janela.title(titulo)
        janela.configure(bg=FUNDO)
        janela.resizable(False, False)
        janela.transient(self.winfo_toplevel())
        janela.grab_set()

        tk.Label(
            janela,
            text=titulo,
            bg=FUNDO,
            fg=TEXTO,
            font=(FONTE, 17, "bold")
        ).pack(anchor="w", padx=24, pady=(22, 16))

        corpo = tk.Frame(janela, bg=FUNDO)
        corpo.pack(fill="both", padx=24)

        tk.Label(
            corpo,
            text="Nome completo",
            bg=FUNDO,
            fg=TEXTO
        ).pack(anchor="w")

        nome = tk.Entry(
            corpo,
            width=38,
            font=("Arial", 11),
            relief="solid",
            bd=1
        )
        nome.pack(fill="x", ipady=7, pady=(5, 14))

        tk.Label(
            corpo,
            text="Telefone",
            bg=FUNDO,
            fg=TEXTO
        ).pack(anchor="w")

        telefone = tk.Entry(
            corpo,
            width=38,
            font=("Arial", 11),
            relief="solid",
            bd=1
        )
        telefone.pack(fill="x", ipady=7, pady=(5, 18))

        if pessoa:
            nome.insert(0, nome_objeto(pessoa))
            telefone.insert(0, telefone_objeto(pessoa))

        resultado = {"salvou": False}

        def salvar():

            n = nome.get().strip()
            t = telefone.get().strip()

            if not n:
                messagebox.showwarning(
                    "Campo obrigatório",
                    "Informe o nome.",
                    parent=janela
                )
                nome.focus_set()
                return

            if not t:
                messagebox.showwarning(
                    "Campo obrigatório",
                    "Informe o telefone.",
                    parent=janela
                )
                telefone.focus_set()
                return

            if len(t) < 8:
                messagebox.showwarning(
                    "Telefone inválido",
                    "Informe um telefone válido.",
                    parent=janela
                )
                telefone.focus_set()
                return

            resultado.update(
                nome=n,
                telefone=t,
                salvou=True
            )

            janela.destroy()

        botoes = tk.Frame(janela, bg=FUNDO)
        botoes.pack(fill="x", padx=24, pady=22)

        tk.Button(
            botoes,
            text="Cancelar",
            command=janela.destroy,
            relief="flat",
            bg="#E8E8E8",
            padx=16,
            pady=8
        ).pack(side="right", padx=(8, 0))

        tk.Button(
            botoes,
            text="Salvar",
            command=salvar,
            relief="flat",
            bg=self.cor,
            fg="white",
            padx=20,
            pady=8
        ).pack(side="right")

        janela.wait_window()

        return resultado

    def novo(self):

        rotulo = (
            "convidado"
            if self.tipo == "convidado"
            else "organizador"
        )

        resultado = self._formulario(f"Novo {rotulo}")

        if resultado.get("salvou"):

            pessoa = criar_pessoa(
                self.tipo,
                resultado["nome"],
                resultado["telefone"]
            )

            self._lista().append(pessoa)

            self.pagina = 1
            self.atualizar()

    def editar(self, pessoa):

        resultado = self._formulario(
            f"Editar {self.titulo[:-1].lower()}",
            pessoa
        )

        if resultado.get("salvou"):

            pessoa.nome = resultado["nome"]
            pessoa.telefone = resultado["telefone"]

            self.atualizar()

    def excluir(self, pessoa):

        if messagebox.askyesno(
            "Confirmar exclusão",
            f"Deseja excluir {nome_objeto(pessoa)}?",
            parent=self
        ):

            self._lista().remove(pessoa)
            self.atualizar()


class TelaInicio(tk.Frame):

    def __init__(self, master, dados, navegar):

        super().__init__(master, bg=FUNDO)

        self.dados = dados

        sidebar = tk.Frame(self, bg=AZUL, width=210)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="🌺 Luau",
            bg=AZUL,
            fg="white",
            font=(FONTE, 22)
        ).pack(anchor="w", padx=18, pady=(28, 25))

        for chave, texto in [
            ("inicio", "⌂  Início"),
            ("convidados", "♧  Convidados"),
            ("organizadores", "♙  Organizadores"),
            ("atividades", "▦  Atividades"),
            ("itens", "🍴  Comida e bebidas"),
            ("materiais", "▣  Materiais"),
            ("resumo", "▤  Resumo")
        ]:

            tk.Button(
                sidebar,
                text=texto,
                anchor="w",
                relief="flat",
                bg=AZUL_ATIVO if chave == "inicio" else AZUL,
                fg="white",
                activebackground=AZUL_ATIVO,
                activeforeground="white",
                font=(FONTE, 10),
                padx=15,
                pady=11,
                command=lambda c=chave: navegar(c)
            ).pack(fill="x", padx=9, pady=2)

        area = tk.Frame(self, bg=FUNDO)
        area.pack(
            side="left",
            fill="both",
            expand=True,
            padx=38,
            pady=35
        )

        tk.Label(
            area,
            text="Bem-vinda ao Luau!",
            bg=FUNDO,
            fg=AZUL,
            font=(FONTE, 25, "bold")
        ).pack(anchor="w")

        tk.Label(
            area,
            text="Organize convidados, atividades e tudo o que seu evento precisa.",
            bg=FUNDO,
            fg="#667085",
            font=(FONTE, 12)
        ).pack(anchor="w", pady=(8, 28))

        grade = tk.Frame(area, bg=FUNDO)
        grade.pack(anchor="w")

        self.contadores = {}

        for i, (chave, titulo, cor) in enumerate([
            ("convidados", "Convidados", "#FADADD"),
            ("organizadores", "Organizadores", "#DDD6F5"),
            ("atividades", "Atividades", "#FDE9C4"),
            ("itens", "Itens cadastrados", "#CDEBD6")
        ]):

            card = tk.Frame(
                grade,
                bg=cor,
                width=230,
                height=145
            )

            card.grid(
                row=i // 2,
                column=i % 2,
                padx=10,
                pady=10
            )

            card.pack_propagate(False)

            tk.Label(
                card,
                text=titulo,
                bg=cor,
                fg=TEXTO,
                font=(FONTE, 12, "bold")
            ).pack(pady=(20, 5))

            self.contadores[chave] = tk.Label(
                card,
                text="0",
                bg=cor,
                fg=AZUL,
                font=("Arial", 27, "bold")
            )

            self.contadores[chave].pack()

        tk.Label(
            area,
            text="Use o menu lateral para acessar cada área do sistema.",
            bg=FUNDO,
            fg="#667085",
            font=(FONTE, 10)
        ).pack(anchor="w", pady=20)

    def atualizar(self):

        self.contadores["convidados"].config(
            text=str(len(self.dados.get("convidados", [])))
        )

        self.contadores["organizadores"].config(
            text=str(len(self.dados.get("organizadores", [])))
        )

        self.contadores["atividades"].config(
            text=str(len(self.dados.get("atividades", [])))
        )

        self.contadores["itens"].config(
            text=str(len(self.dados.get("itens", [])))
        )
