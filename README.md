# 🌺 Luau — Sistema de Organização de Eventos

Sistema web para organizar um luau: convidados e organizadores, atividades, inscrições e controle de alimentos, bebidas e materiais. Projeto da disciplina de **Programação Orientada a Objetos**.

A versão 2 evolui a aplicação Tkinter da versão 1 para **Flask + banco SQLite + HTML, CSS e JavaScript**, mantendo o mesmo domínio, as regras de negócio, o encapsulamento e as exceções personalizadas.

## Autoras

| Integrante | Responsabilidade |
|---|---|
| **Camyla** | Pessoas e atividades: models, repositories, services e testes; UML e casos de uso |
| **Kauany** | Banco de dados, itens, inscrições e exceções: models, repositories, services e testes; DER e descrição das tabelas |
| **Julie** | Telas de pessoas e itens, CSS e JS globais, documento de visão |
| **Esther** | Estrutura do projeto, esqueleto Flask, telas de atividades, inscrições e resumo, README, arquitetura e revisão final |

## Funcionalidades

- **Convidados e organizadores:** cadastrar, listar, buscar, editar e excluir (convidados têm presença confirmada; organizadores têm função).
- **Atividades:** cadastrar atividades esportivas e recreativas, com horário, limite de participantes e status; buscar, editar e excluir.
- **Inscrições:** inscrever convidados, cancelar (a vaga é liberada) e acompanhar as vagas, com mensagens claras para atividade lotada e inscrição duplicada.
- **Alimentos, bebidas e materiais:** cadastro com filtro por categoria, busca, tela de detalhes e ajuste de estoque (adicionar e retirar, sem deixar negativo).
- **Resumo do luau:** totais de convidados, organizadores, atividades, inscrições, itens e unidades.
- **Interface:** responsiva (computador e celular), validação de formulários no navegador, campos com erro destacados e confirmação antes de excluir.
- **Dados persistentes:** tudo fica salvo no banco e continua lá depois de reiniciar o servidor.

## Pré-requisitos

- Python 3.10 ou superior
- Um navegador atual

## Instalação e execução

```bash
git clone https://github.com/esthercarrvalho/luau.git
cd luau

python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate

pip install -r requirements.txt

python popular_exemplo.py        # opcional: cadastra os dados de exemplo
python run.py
```

Abra http://127.0.0.1:5000 no navegador. Para parar o servidor, use `Ctrl + C`.

Variáveis de ambiente opcionais:

| Variável | Para que serve |
|---|---|
| `LUAU_DATABASE` | Caminho do arquivo do banco. Padrão: `luau.db` na raiz do projeto |
| `LUAU_SECRET_KEY` | Chave da sessão do Flask. Sem ela, uma chave aleatória é gerada a cada execução |
| `LUAU_DEBUG=1` | Liga o modo debug (somente em desenvolvimento) |

Nenhuma senha ou segredo deve ser enviado ao repositório.

## Banco de dados

- SQLite, sem nenhuma instalação extra (já vem com o Python).
- O script de criação é o [`schema.sql`](schema.sql). A aplicação o executa sozinha ao iniciar e cria o arquivo `luau.db`; ele nunca apaga dados existentes.
- Para começar do zero, pare o servidor e apague o `luau.db`.
- Tabelas, atributos, chaves e relacionamentos: [`docs/tabelas.md`](docs/tabelas.md). Diagrama: [`docs/diagramas/der.png`](docs/diagramas/der.png).
- O `luau.db` está no `.gitignore`: o banco não vai para o GitHub, só o script que o cria.

## Testes

```bash
python -m unittest discover -s tests -t .
```

| Arquivo | O que cobre |
|---|---|
| `tests/test_models.py` | Validações, encapsulamento, herança e exceções personalizadas |
| `tests/test_repositories.py` | CRUD completo no banco, restrições do banco e falha técnica |
| `tests/test_services.py` | Regras de negócio: inscrição única, vagas, cancelamento, nomes únicos, estoque |
| `tests/test_persistencia.py` | Os dados continuam salvos depois de reiniciar a aplicação |
| `tests/test_fluxos_web.py` | Fluxos principais pela interface web (pessoas, atividades, inscrições, itens, resumo, erros) |
| `tests/test_arquitetura.py` | Só os repositories têm SQL; nenhum `except` genérico; sem segredos no código |

Cada teste usa um banco temporário, então rodar os testes não mexe no seu `luau.db`.

## Estrutura do projeto

```
luau/
├── run.py                    # ponto de entrada
├── config.py                 # configurações
├── schema.sql                # criação do banco
├── popular_exemplo.py        # dados de exemplo
├── requirements.txt
├── app/
│   ├── __init__.py           # fábrica create_app()
│   ├── servicos.py           # monta repositories e services
│   ├── errors.py             # tratamento de erros
│   ├── exemplo.py            # dados de exemplo
│   ├── routes/               # rotas web (blueprints)
│   ├── services/             # casos de uso
│   ├── models/               # classes do domínio
│   ├── repositories/         # único lugar com SQL
│   └── exceptions/           # exceções personalizadas
├── templates/                # HTML (base.html e telas)
├── static/                   # css/ e js/
├── tests/                    # testes automatizados
└── docs/                     # visão, arquitetura, tabelas, diagramas
```

## Arquitetura

A rota chama o service, o service chama o repository e o repository devolve objetos do model. Só `repositories/` escreve SQL. A descrição completa, o fluxo de uma operação, as regras garantidas pelo banco e o tratamento de erros estão em [`docs/arquitetura.md`](docs/arquitetura.md).

## Documentação e links

- [Documento de visão](docs/documento-de-visao.md) (versão 2) · [versão 1 em PDF](docs/Documento%20de%20Vis%C3%A3o%20%E2%80%94%20Luau%20%28v1%29.pdf)
- [Arquitetura](docs/arquitetura.md)
- [Tabelas do banco](docs/tabelas.md) · [DER](docs/diagramas/der.png)
- [Diagrama de classes](docs/diagrama-classes.md) · [Casos de uso](docs/casos-de-uso.md)
- 🎨 [Protótipo no Figma](https://www.figma.com/design/X4fpoP2h1sRjUcDg5Iix5x/Luau---POO?node-id=0-1&t=1oum6a2kbCLSq8Bn-1)
- 📁 [Documentação do projeto (Google Docs)](https://docs.google.com/document/d/1Ga3x1aWDGwEelz5g9z7fuLs41-DRnisP8qcn2T6c4AE/edit?usp=sharing)
- 🖼️ [Slide inicial]([https://canva.link/c0rvir2b1l70wk6](https://canva.link/c5gvajy4fro5fbd))

## Trabalho em equipe

- Um branch por pessoa, commits frequentes e pequenos, com mensagem clara. Exemplos: `Adiciona validação de quantidade no Item`, `Cria tela de atividades`.
- A integração é feita em conjunto, com testes.
- Nenhum segredo publicado: o repositório não contém senhas, tokens ou dados pessoais. `__pycache__`, bancos locais e arquivos `.env` estão no `.gitignore`.

---

<p align="center">Feito com 🌴 pelo grupo do Luau</p>
