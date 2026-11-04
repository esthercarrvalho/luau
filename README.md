# 🌺 Luau — Sistema de Organização de Eventos

Sistema desktop para organizar um luau, com cadastro de convidados e organizadores, atividades, inscrições e controle de comida, bebidas e materiais. Desenvolvido para a disciplina de **Programação Orientada a Objetos (POO)**, com interface gráfica em Tkinter.

---

## 📖 Descrição

O Luau reúne em um só lugar tudo o que a equipe organizadora precisa acompanhar durante o evento:

- quem participa (convidados) e quem organiza;
- quais atividades acontecem, quantas vagas têm e quem está inscrito;
- quais alimentos, bebidas e materiais estão cadastrados e em que quantidade;
- um resumo geral com os números do evento.

O sistema foi construído aplicando os pilares da POO: classes e objetos, encapsulamento, herança, polimorfismo, exceções e relacionamento entre objetos. A interface segue o protótipo criado no Figma.

---

## 👩‍💻 Autores

| Integrante | Responsabilidade |
|---|---|
| **Camyla** | Classes `Pessoa`, `Convidado`, `Organizador`, `Atividade`, `AtividadeEsportiva` e `AtividadeRecreativa` |
| **Kauany** | Classes `Item`, `Alimento`, `Bebida`, `Material`, `Inscricao` e exceções do sistema |
| **Julie** | Interface gráfica: menu principal, navegação e telas de convidados e organizadores |
| **Esther** | Interface gráfica: telas de atividades, inscrições, alimentos, bebidas, materiais e resumo do luau |

---

## ✨ Funcionalidades

- 👥 **Convidados e organizadores:** cadastro, busca, edição e exclusão.
- 📅 **Atividades:** criação de atividades esportivas e recreativas, com horário, limite de participantes e status.
- 📝 **Inscrições:** inscrição de convidados em atividades, com controle de vagas e bloqueio de inscrição duplicada.
- 🍴 **Comida e bebidas:** cadastro de alimentos e bebidas, com filtro por categoria e detalhes de cada item.
- 📦 **Materiais:** controle dos materiais necessários para o evento.
- 📋 **Resumo do luau:** painel com a quantidade de convidados, atividades, itens de comida e bebida e materiais.
- 🔍 **Busca e paginação** nas listas.
- ⚠️ **Validações:** nomes vazios, quantidades negativas, atividades lotadas e dados inválidos geram mensagens claras na tela.

### Pilares de POO aplicados

| Pilar | Onde aparece |
|---|---|
| Classes e objetos | Pessoas, atividades, itens e inscrições |
| Encapsulamento | Atributos privados com `@property` e setters que validam os dados |
| Herança | `Convidado` e `Organizador` herdam de `Pessoa`; `Alimento`, `Bebida` e `Material` herdam de `Item`; as atividades herdam de `Atividade` |
| Polimorfismo | Cada classe filha implementa `descrever()` do seu jeito |
| Exceções | `EventoError` e suas filhas: `AtividadeLotadaError`, `ParticipanteDuplicadoError`, `QuantidadeInvalidaError` e `DadoInvalidoError` |
| Relacionamento entre objetos | `Inscricao` liga um `Convidado` a uma `Atividade` |

---

## 🛠️ Tecnologias

- [Python 3](https://www.python.org/)
- [Tkinter](https://docs.python.org/3/library/tkinter.html) (interface gráfica, já incluído no Python)
- [Figma](https://www.figma.com/) (protótipo das telas)
- Git e GitHub (versionamento)

---

## 🗂️ Estrutura do projeto

```
luau/
├── main.py                  # ponto de entrada do sistema
├── excecoes.py              # exceções personalizadas
├── inscricao.py             # relaciona convidado e atividade
├── telas_esther.py          # telas de atividades, comida e bebidas, materiais e resumo
├── pessoas/
│   ├── pessoa.py
│   ├── convidado.py
│   └── organizador.py
├── atividades/
│   ├── atividade.py         # classe abstrata
│   ├── esportiva.py
│   └── recreativa.py
├── itens/
│   ├── item.py              # classe abstrata
│   ├── alimento.py
│   ├── bebida.py
│   ├── material.py
│   └── gerenciador_itens.py
├── testes_camyla.py
├── testes_kauany.py
└── docs/                    # documentação do projeto
```

---

## 📋 Pré-requisitos

- **Python 3.10 ou superior**
- **Tkinter** (já vem com o instalador oficial do Python no Windows e no macOS; no Linux: `sudo apt install python3-tk`)

Para conferir:

```bash
python --version
python -m tkinter
```

---

## ▶️ Como executar

1. Baixe ou clone o repositório e abra a pasta do projeto no terminal.

2. Execute o arquivo principal:

   ```bash
   python main.py
   ```

3. Para rodar os testes das classes:

   ```bash
   python testes_camyla.py
   python testes_kauany.py
   ```

---

## 🔗 Links

- 📁 **Documentação:** https://docs.google.com/document/d/1Ga3x1aWDGwEelz5g9z7fuLs41-DRnisP8qcn2T6c4AE/edit?usp=sharing
- 🎨 **Protótipo no Figma:** https://www.figma.com/design/X4fpoP2h1sRjUcDg5Iix5x/Luau---POO?node-id=0-1&t=1oum6a2kbCLSq8Bn-1
- **Slide inicial:** https://canva.link/c0rvir2b1l70wk6

---

## 🤝 Boas práticas adotadas

- **Commits frequentes** e com mensagens claras. Exemplos: `Adiciona validação de quantidade no Item`, `Cria tela de atividades`, `Corrige busca na tela de materiais`.
- Cada integrante trabalhou na sua parte, e a integração foi feita em conjunto, com testes.
- **Nenhum segredo publicado:** o repositório não contém senhas, tokens ou dados pessoais.

---

<p align="center">Feito com 🌴 pelo grupo do Luau</p>
