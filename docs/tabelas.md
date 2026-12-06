# Banco de dados: tabelas, atributos, chaves e relacionamentos

SQLite. O script completo está em [`../schema.sql`](../schema.sql) e é executado automaticamente ao iniciar a aplicação (`CREATE ... IF NOT EXISTS`, sem apagar dados). Diagrama: [`diagramas/der.png`](diagramas/der.png).

## pessoas

Guarda convidados e organizadores (herança de `Pessoa`).

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | **PK**, autoincremento | Identificador |
| `tipo` | TEXT | NOT NULL, `convidado` ou `organizador` | Qual classe o registro representa |
| `nome` | TEXT | NOT NULL, não vazio | Nome |
| `idade` | INTEGER | NOT NULL, 0 a 130 | Idade |
| `telefone` | TEXT | NOT NULL, não vazio | Telefone |
| `email` | TEXT | NOT NULL, **UNIQUE** (sem diferenciar maiúsculas) | E-mail |
| `funcao` | TEXT | obrigatório para organizador, nulo para convidado | Função no evento |
| `confirmado` | INTEGER | NOT NULL, 0 ou 1, padrão 0 | Presença confirmada (convidado) |

## atividades

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | **PK**, autoincremento | Identificador |
| `tipo` | TEXT | NOT NULL, `Esportiva` ou `Recreativa` | Subclasse da atividade |
| `nome` | TEXT | NOT NULL, **UNIQUE** | Nome |
| `horario` | TEXT | NOT NULL, formato HH:MM | Horário |
| `limite` | INTEGER | NOT NULL, maior que 0 | Máximo de participantes |
| `status` | TEXT | NOT NULL, `Confirmada` ou `Pendente` | Situação |

## itens

Guarda alimentos, bebidas e materiais (herança de `Item`). As colunas específicas ficam nulas nas outras categorias.

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | **PK**, autoincremento | Identificador |
| `categoria` | TEXT | NOT NULL, `Alimento`, `Bebida` ou `Material` | Subclasse do item |
| `nome` | TEXT | NOT NULL, **UNIQUE** | Nome |
| `quantidade` | INTEGER | NOT NULL, maior ou igual a 0 | Estoque |
| `validade` | TEXT | só Alimento (AAAA-MM-DD, opcional) | Validade |
| `vegetariano` | INTEGER | só Alimento, 0 ou 1 | Vegetariano |
| `volume_ml` | REAL | só Bebida, maior que 0 | Volume de cada unidade |
| `alcoolica` | INTEGER | só Bebida, 0 ou 1 | Bebida alcoólica |
| `reutilizavel` | INTEGER | só Material, 0 ou 1 | Reutilizável ou descartável |

## inscricoes

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | **PK**, autoincremento | Identificador |
| `pessoa_id` | INTEGER | NOT NULL, **FK** → `pessoas.id`, `ON DELETE CASCADE` | Convidado inscrito |
| `atividade_id` | INTEGER | NOT NULL, **FK** → `atividades.id`, `ON DELETE RESTRICT` | Atividade |
| `data` | TEXT | NOT NULL, padrão: data e hora atuais | Quando se inscreveu |
| | | **UNIQUE** (`pessoa_id`, `atividade_id`) | Sem inscrição duplicada |

## Relacionamentos

- **pessoas 1 — N inscricoes:** um convidado pode ter várias inscrições. Apagar o convidado apaga as inscrições dele (a vaga é liberada).
- **atividades 1 — N inscricoes:** uma atividade tem várias inscrições. Uma atividade com inscrições não pode ser apagada.
- **pessoas N — N atividades:** resolvido pela tabela `inscricoes`.
- `itens` não tem relacionamentos com as demais tabelas.

## Gatilhos (triggers)

| Gatilho | O que impede |
|---|---|
| `trg_inscricao_atividade_lotada` | Inserir inscrição quando `COUNT(inscricoes)` já atingiu o `limite` |
| `trg_atividade_limite_menor_que_inscritos` | Reduzir o `limite` abaixo do número de inscritos |
| `trg_inscricao_somente_convidado` | Inscrever uma pessoa que não é convidado |

## Como ver o banco

O arquivo `luau.db` é criado na raiz do projeto na primeira execução. Para olhar as tabelas: `sqlite3 luau.db ".tables"` ou o programa gratuito *DB Browser for SQLite*.
