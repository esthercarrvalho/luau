# Arquitetura do Luau (versão 2, web)

Este documento descreve a arquitetura **realmente implementada**.

## Camadas

```
Navegador (HTML + CSS + JS)
        │  requisição HTTP
        ▼
routes/        recebe a requisição, converte tipos (texto → número), chama o
               service, escolhe o template e a mensagem de retorno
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
Banco SQLite (schema.sql)
```

Regras que valem para todo o código (e que `tests/test_arquitetura.py` verifica):

- A rota chama o service; o service chama o repository; o repository devolve objetos do model.
- Só `repositories/` escreve SQL ou abre conexão (`repositories/conexao.py`).
- Rotas e templates não leem atributos privados: usam propriedades e métodos.
- Models e services não conhecem o Flask; rotas não importam repositories nem models.
- Não existe `except` genérico: cada rota captura as exceções do domínio pelo nome.
- A validação do navegador (JavaScript) é só conforto; todas as regras são verificadas de novo no back-end.

## Pastas

| Pasta ou arquivo | Responsabilidade |
|---|---|
| `run.py` | Ponto de entrada: `python run.py` |
| `config.py` | Configurações; caminho do banco e chave da sessão vêm de variáveis de ambiente |
| `schema.sql` | Script de criação das tabelas, restrições e gatilhos |
| `popular_exemplo.py`, `app/exemplo.py` | Preenchem o banco com os dados de exemplo da versão 1 |
| `app/__init__.py` | Fábrica `create_app()`: cria o Flask, o banco e os services |
| `app/servicos.py` | Monta repositories e services (composição) e os entrega às rotas |
| `app/errors.py` | Converte exceções em páginas compreensíveis |
| `app/routes/` | Blueprints: `main`, `pessoas`, `atividades`, `inscricoes`, `itens` |
| `app/services/` | `PessoaService`, `AtividadeService`, `InscricaoService`, `ItemService`, `ResumoService` |
| `app/models/` | `Pessoa`, `Convidado`, `Organizador`, `Atividade` (+ Esportiva e Recreativa), `Item` (+ Alimento, Bebida, Material), `Inscricao` |
| `app/repositories/` | `PessoaRepository`, `AtividadeRepository`, `ItemRepository`, `InscricaoRepository` e `conexao.py` |
| `app/exceptions/` | Exceções personalizadas |
| `templates/` | HTML (Jinja2) com `base.html` e o menu lateral |
| `static/css`, `static/js` | `base.css` e `global.css`; `global.js` |
| `tests/` | Testes automatizados |
| `docs/` | Documentação e diagramas |

## Fluxo de uma operação: inscrever um convidado

1. `/inscricoes/nova` envia o formulário (convidado e atividade).
2. `routes/inscricoes.py` converte os campos em inteiros e chama `InscricaoService.inscrever()`.
3. O service busca o convidado e a atividade pelos repositories e confere se já existe inscrição.
4. Cria um `Inscricao` (model) e chama `registrar()`: o model confere as vagas e levanta `AtividadeLotadaError` se não houver.
5. `InscricaoRepository.criar()` grava a linha. O banco ainda confere, por gatilho, se a atividade não lotou e se a pessoa não está inscrita (última defesa contra duas inscrições ao mesmo tempo).
6. O resultado volta: repository → service → rota → mensagem na tela.

Cancelar segue o caminho inverso: `Inscricao.cancelar()` libera a vaga no model e o repository apaga a linha. As vagas ocupadas nunca ficam gravadas em duplicidade: são sempre um `COUNT` das inscrições.

## Regras garantidas no banco

| Regra | Como o banco garante |
|---|---|
| Mesma pessoa não se inscreve duas vezes na mesma atividade | `UNIQUE (pessoa_id, atividade_id)` |
| Atividade lotada não aceita inscrição | gatilho `trg_inscricao_atividade_lotada` |
| Limite não pode ficar abaixo dos inscritos | gatilho `trg_atividade_limite_menor_que_inscritos` |
| Só convidados se inscrevem | gatilho `trg_inscricao_somente_convidado` |
| Cancelar libera a vaga | vagas = `limite` − `COUNT(inscricoes)`; basta apagar a linha |
| Não há dois itens/atividades com o mesmo nome | `UNIQUE` + conferência com `casefold` no repository (vale também para letras acentuadas) |
| E-mail único por pessoa | `UNIQUE COLLATE NOCASE` |
| Excluir convidado remove as inscrições dele | `ON DELETE CASCADE` |
| Atividade com inscritos não é excluída | `ON DELETE RESTRICT` |

## Tratamento de erros

| Situação | Exceção | Código HTTP |
|---|---|---|
| Dado inválido (nome vazio, limite ≤ 0, horário errado, e-mail inválido) | `DadoInvalidoError` | 400 |
| Quantidade negativa ou estoque insuficiente | `QuantidadeInvalidaError` | 400 |
| Nome ou e-mail já cadastrado | `RegistroDuplicadoError` | 409 |
| Atividade sem vagas | `AtividadeLotadaError` | 409 |
| Convidado já inscrito | `ParticipanteDuplicadoError` | 409 |
| Registro inexistente | `RegistroNaoEncontradoError` | 404 |
| Falha técnica do banco | `ErroDePersistenciaError` | 500 (mensagem neutra; o detalhe vai só para o log) |
| Falha inesperada | — | 500 (mensagem neutra; traceback só no log) |

`repositories/conexao.py` converte `sqlite3.Error` em `ErroDePersistenciaError`, registrando o problema no log sem expor caminhos ou SQL ao usuário.

## Encapsulamento

Todos os atributos dos models são privados (`__nome`, `__quantidade`...) e expostos por `@property` somente leitura. Alterar o estado exige métodos que validam (`atualizar_dados`, `adicionar`, `retirar`, `reservar_vaga`...). `atualizar_dados` valida todos os campos antes de aplicar qualquer um, então um erro não deixa o objeto pela metade. O `id` do banco é guardado no objeto, mas só o repository o define (no construtor).

## Diagramas

- [DER](diagramas/der.png) e [descrição das tabelas](tabelas.md)
- [Diagrama de classes](diagramas/classes.png)
- [Diagrama de casos de uso](diagramas/casos_de_uso.png)

(Os arquivos `.dot` ao lado das imagens são os códigos-fonte; para gerar de novo: `dot -Tpng arquivo.dot -o arquivo.png`.)
