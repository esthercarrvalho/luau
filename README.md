# 🌺 Luau — Sistema de Organização de Eventos

Sistema web para organizar um luau: convidados e organizadores, atividades, inscrições e controle de comida, bebidas e materiais. Projeto da disciplina de **Programação Orientada a Objetos**. A versão 2 evolui a aplicação Tkinter da versão 1 para **Flask + banco relacional + HTML, CSS e JavaScript**, mantendo o mesmo domínio, as regras de negócio, o encapsulamento e as exceções personalizadas.

> **Estado do projeto:** a estrutura web, as telas de atividades, inscrições e resumo e os testes dos fluxos estão prontos. Os repositories e o banco ainda estão em desenvolvimento; até lá os dados ficam em memória e **não persistem ao reiniciar**. Veja a tabela de situação em [`docs/arquitetura.md`](docs/arquitetura.md).

## Autoras

| Integrante | Responsabilidade |
|---|---|
| **Camyla** | Pessoas e atividades: models, repositories, services e testes; UML e casos de uso |
| **Kauany** | Banco de dados, itens, inscrições e exceções: models, repositories, services e testes; DER e descrição das tabelas |
| **Julie** | Telas de pessoas e itens, CSS e JS globais, documento de visão |
| **Esther** | Estrutura do projeto, esqueleto Flask, telas de atividades, inscrições e resumo, README, arquitetura e revisão final |

## Funcionalidades

- **Atividades:** cadastrar, buscar, editar e excluir atividades esportivas e recreativas, com horário, limite de participantes e status.
- **Inscrições:** inscrever convidados, cancelar (a vaga é liberada) e acompanhar as vagas de cada atividade, com mensagens claras para atividade lotada e inscrição duplicada.
- **Resumo do luau:** totais de convidados, organizadores, atividades, inscrições, alimentos, bebidas e materiais.
- **Convidados, organizadores, comida e bebidas, materiais:** telas em desenvolvimento (Julie).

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

python run.py
```

Abra http://127.0.0.1:5000 no navegador.

Variáveis de ambiente opcionais:

| Variável | Para que serve |
|---|---|
| `LUAU_SECRET_KEY` | Chave da sessão do Flask. Sem ela, uma chave aleatória é gerada a cada execução |
| `LUAU_DEBUG=1` | Liga o modo debug (somente em desenvolvimento) |

Nenhuma senha ou segredo deve ser enviado ao repositório.

## Banco de dados

A configuração do banco (`schema.sql`, conexão e instruções para criar as tabelas) será documentada aqui quando a camada de persistência estiver pronta.

## Testes

```bash
python -m unittest discover -s tests -t .
```

Os testes em `tests/test_fluxos_web.py` cobrem os fluxos principais pela interface web: cadastro, edição e exclusão de atividades, inscrição, inscrição duplicada, atividade lotada, cancelamento com liberação de vaga, resumo e erros inesperados.

## Estrutura do projeto

```
luau/
├── run.py                   # ponto de entrada
├── config.py                # configurações
├── requirements.txt
├── app/
│   ├── __init__.py          # fábrica create_app()
│   ├── errors.py            # tratamento de erros
│   ├── routes/              # rotas web (blueprints)
│   ├── services/            # casos de uso
│   ├── models/              # classes do domínio
│   ├── repositories/        # acesso ao banco
│   └── exceptions/          # exceções personalizadas
├── templates/               # HTML (base.html, telas)
├── static/                  # css/ e js/
├── tests/                   # testes automatizados
└── docs/                    # visão, arquitetura, diagramas
```

Os arquivos da versão 1 (`main.py`, `telas_esther.py`, `tela_julie.py`, `pessoas/`, `itens/`, `inscricao.py`, `excecoes.py`, `testes_kauany.py`) continuam na raiz até serem movidos para `app/` e `tests/`. Depois da migração, esta seção deve ser atualizada.

## Arquitetura

A rota chama o service, o service chama o repository e o repository devolve objetos do model. Só `repositories/` escreve SQL. A descrição completa, o fluxo de uma operação e o contrato entre as camadas estão em [`docs/arquitetura.md`](docs/arquitetura.md).

## Documentação e links

- [Arquitetura](docs/arquitetura.md)
- [Documento de visão](docs/Documento%20de%20Vis%C3%A3o%20%E2%80%94%20Luau.pdf)
- 🎨 [Protótipo no Figma](https://www.figma.com/design/X4fpoP2h1sRjUcDg5Iix5x/Luau---POO?node-id=0-1&t=1oum6a2kbCLSq8Bn-1)
- 📁 [Documentação do projeto (Google Docs)](https://docs.google.com/document/d/1Ga3x1aWDGwEelz5g9z7fuLs41-DRnisP8qcn2T6c4AE/edit?usp=sharing)
- 🖼️ [Slide inicial](https://canva.link/c0rvir2b1l70wk6)

## Trabalho em equipe

- Um branch por pessoa, commits frequentes e pequenos, com mensagem clara. Exemplos: `Adiciona validação de quantidade no Item`, `Cria tela de atividades`.
- A integração é feita em conjunto, com testes.
- Nenhum segredo publicado: o repositório não contém senhas, tokens ou dados pessoais. `__pycache__`, bancos locais e arquivos `.env` estão no `.gitignore`.

---

<p align="center">Feito com 🌴 pelo grupo do Luau</p>
