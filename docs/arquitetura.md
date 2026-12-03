# Arquitetura do Luau (versão 2, web)

Este documento descreve o que está implementado hoje. Onde algo ainda é
provisório, está marcado como **provisório**.

## Camadas

```
Navegador (HTML + CSS + JS)
        │  requisição HTTP
        ▼
routes/        recebe a requisição, converte tipos, chama o service,
               escolhe o template e a mensagem de retorno
        │
        ▼
services/      coordena o caso de uso (cadastrar, inscrever, cancelar...)
        │
        ▼
models/        regras de negócio, validações e encapsulamento
        │
        ▼
repositories/  único lugar com SQL; lê e grava no banco relacional
        │
        ▼
Banco de dados (SQLite/PostgreSQL)
```

Regras que valem para todo o código:

- A rota chama o service, o service chama o repository e o repository devolve
  objetos do model.
- Só `repositories/` escreve SQL ou abre conexão. Rotas, templates e services
  não acessam o banco.
- As rotas e os templates não leem atributos privados dos objetos; usam
  propriedades e métodos.
- A validação feita no navegador é só conforto: todas as regras são verificadas
  de novo no back-end.

## Pastas

| Pasta ou arquivo | Responsabilidade |
|---|---|
| `run.py` | Ponto de entrada: `python run.py` |
| `config.py` | Configurações; segredos vêm de variáveis de ambiente |
| `app/__init__.py` | Fábrica `create_app()`: cria o Flask e registra rotas e erros |
| `app/errors.py` | Converte exceções em páginas compreensíveis |
| `app/routes/` | Blueprints: `main`, `atividades`, `inscricoes`, `pessoas`, `itens` |
| `app/services/` | Casos de uso |
| `app/models/` | Classes do domínio |
| `app/repositories/` | Acesso ao banco |
| `app/exceptions/` | Exceções personalizadas |
| `templates/` | HTML (Jinja2), com `base.html` e o menu lateral |
| `static/` | CSS e JavaScript |
| `tests/` | Testes automatizados |
| `docs/` | Documentação e diagramas |

## Fluxo de uma operação: inscrever um convidado

1. A tela `/inscricoes/nova` envia o formulário (convidado e atividade).
2. `routes/inscricoes.py` converte os campos para inteiros e chama
   `inscricao_service.inscrever()`.
3. O service verifica se o convidado já está inscrito e se há vaga.
4. Se der certo, a rota guarda a mensagem de sucesso e redireciona para a
   lista. Se não, o service levanta `ParticipanteDuplicadoError`,
   `AtividadeLotadaError` ou `DadoInvalidoError`; a rota captura cada uma
   delas pelo nome e mostra a mensagem no próprio formulário.

## Tratamento de erros

- As rotas capturam apenas exceções específicas do domínio, nunca `except`
  genérico.
- `app/errors.py` tem uma rede de segurança para `EventoError` (400),
  `RegistroNaoEncontradoError` (404) e página inexistente (404).
- Falhas inesperadas viram a página 500 com mensagem neutra. O traceback vai só
  para o log, nunca para o usuário.

| Situação | Exceção | Código HTTP |
|---|---|---|
| Dado inválido (nome vazio, limite menor ou igual a zero, horário errado) | `DadoInvalidoError` | 400 |
| Atividade sem vagas | `AtividadeLotadaError` | 409 |
| Convidado já inscrito | `ParticipanteDuplicadoError` | 409 |
| Registro inexistente | `RegistroNaoEncontradoError` | 404 |

## Contrato dos services

Estes são os métodos que as telas esperam. Quem implementar o service real deve
manter estes nomes, argumentos e retornos.

**`atividade_service`** (Camyla)

| Método | Retorno |
|---|---|
| `listar(busca="")` | lista de atividades |
| `obter(atividade_id)` | atividade, ou `RegistroNaoEncontradoError` |
| `cadastrar(nome, horario, limite, status, tipo)` | atividade |
| `atualizar(atividade_id, nome, horario, limite, status, tipo)` | atividade |
| `excluir(atividade_id)` | nada |
| `STATUS_VALIDOS`, `TIPOS_VALIDOS` | tuplas de texto |

Cada atividade expõe `id`, `nome`, `horario`, `limite`, `status`, `tipo`,
`ocupadas`, `vagas` e `lotada`.

**`inscricao_service`** (Kauany)

| Método | Retorno |
|---|---|
| `listar(busca="", atividade_id=None)` | lista de inscrições |
| `inscrever(convidado_id, atividade_id)` | inscrição |
| `cancelar(inscricao_id)` | nada; a vaga volta a ficar livre |
| `contar()` | inteiro |

Cada inscrição expõe `id`, `convidado_id`, `convidado_nome`, `atividade_id` e
`atividade_nome`.

**`pessoa_service`** (Camyla): `listar_convidados()` (objetos com `id` e
`nome`), `contar_convidados()` e `contar_organizadores()`.

**`item_service`** (Kauany): `contar_alimentos_e_bebidas()`,
`contar_materiais()`, `somar_unidades_alimentos_e_bebidas()` e
`somar_unidades_materiais()`.

**`resumo_service`** (Esther) só combina os números dos services acima.

## Situação atual

| Parte | Situação |
|---|---|
| Esqueleto Flask, rotas, templates, CSS base e tratamento de erros | Pronto |
| Telas de início, atividades, inscrições e resumo | Prontas |
| `resumo_service` | Pronto |
| `atividade_service`, `inscricao_service`, `pessoa_service`, `item_service` | **Provisórios**: guardam os dados em memória (`app/services/_memoria.py`) até os repositories existirem |
| Banco de dados (`schema.sql`, conexão) e `repositories/` | Pendente (Kauany e Camyla) |
| Telas de pessoas e de itens (`routes/pessoas.py`, `routes/itens.py`) | Placeholder até a Julie entregar |
| Classes do domínio em `app/models/` | Ainda nas pastas da versão 1 (`pessoas/`, `itens/`, `inscricao.py`, `excecoes.py`) |

Ao trocar um service provisório pelo real, apague `_memoria.py` quando nenhum
service o usar mais e atualize esta tabela.
