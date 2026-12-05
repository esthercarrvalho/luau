-- Esquema do banco do Luau (SQLite).
-- É executado pela aplicação ao iniciar (CREATE ... IF NOT EXISTS), então
-- pode rodar quantas vezes for preciso sem apagar dados.

PRAGMA foreign_keys = ON;

-- Convidados e organizadores ficam na mesma tabela (herança de Pessoa).
-- "funcao" só existe para organizador; "confirmado" só vale para convidado.
CREATE TABLE IF NOT EXISTS pessoas (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo        TEXT    NOT NULL CHECK (tipo IN ('convidado', 'organizador')),
    nome        TEXT    NOT NULL CHECK (length(trim(nome)) > 0),
    idade       INTEGER NOT NULL CHECK (idade BETWEEN 0 AND 130),
    telefone    TEXT    NOT NULL CHECK (length(trim(telefone)) > 0),
    email       TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    funcao      TEXT,
    confirmado  INTEGER NOT NULL DEFAULT 0 CHECK (confirmado IN (0, 1)),
    CHECK (
        (tipo = 'organizador' AND funcao IS NOT NULL)
        OR (tipo = 'convidado' AND funcao IS NULL)
    )
);

CREATE TABLE IF NOT EXISTS atividades (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo      TEXT    NOT NULL CHECK (tipo IN ('Esportiva', 'Recreativa')),
    nome      TEXT    NOT NULL UNIQUE COLLATE NOCASE CHECK (length(trim(nome)) > 0),
    horario   TEXT    NOT NULL CHECK (horario GLOB '[0-2][0-9]:[0-5][0-9]'),
    limite    INTEGER NOT NULL CHECK (limite > 0),
    status    TEXT    NOT NULL CHECK (status IN ('Confirmada', 'Pendente'))
);

-- Alimentos, bebidas e materiais ficam na mesma tabela (herança de Item).
-- As colunas específicas de cada categoria ficam NULL nas demais.
CREATE TABLE IF NOT EXISTS itens (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    categoria     TEXT    NOT NULL CHECK (categoria IN ('Alimento', 'Bebida', 'Material')),
    nome          TEXT    NOT NULL UNIQUE COLLATE NOCASE CHECK (length(trim(nome)) > 0),
    quantidade    INTEGER NOT NULL CHECK (quantidade >= 0),
    validade      TEXT,                                     -- Alimento (AAAA-MM-DD)
    vegetariano   INTEGER CHECK (vegetariano IN (0, 1)),    -- Alimento
    volume_ml     REAL    CHECK (volume_ml > 0),            -- Bebida
    alcoolica     INTEGER CHECK (alcoolica IN (0, 1)),      -- Bebida
    reutilizavel  INTEGER CHECK (reutilizavel IN (0, 1))    -- Material
);

-- Relaciona um convidado a uma atividade.
--  * UNIQUE impede a mesma pessoa duas vezes na mesma atividade.
--  * Apagar um convidado apaga as inscrições dele (a vaga é liberada).
--  * Uma atividade com inscrições não pode ser apagada (RESTRICT).
CREATE TABLE IF NOT EXISTS inscricoes (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    pessoa_id     INTEGER NOT NULL REFERENCES pessoas (id) ON DELETE CASCADE,
    atividade_id  INTEGER NOT NULL REFERENCES atividades (id) ON DELETE RESTRICT,
    data          TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    UNIQUE (pessoa_id, atividade_id)
);

CREATE INDEX IF NOT EXISTS idx_inscricoes_atividade ON inscricoes (atividade_id);

-- Última defesa das regras de vagas: mesmo que um service falhe, o banco recusa.
CREATE TRIGGER IF NOT EXISTS trg_inscricao_atividade_lotada
BEFORE INSERT ON inscricoes
WHEN (SELECT COUNT(*) FROM inscricoes WHERE atividade_id = NEW.atividade_id)
     >= (SELECT limite FROM atividades WHERE id = NEW.atividade_id)
BEGIN
    SELECT RAISE(ABORT, 'atividade lotada');
END;

CREATE TRIGGER IF NOT EXISTS trg_atividade_limite_menor_que_inscritos
BEFORE UPDATE OF limite ON atividades
WHEN NEW.limite < (SELECT COUNT(*) FROM inscricoes WHERE atividade_id = NEW.id)
BEGIN
    SELECT RAISE(ABORT, 'limite menor que inscritos');
END;

-- Só convidados podem se inscrever.
CREATE TRIGGER IF NOT EXISTS trg_inscricao_somente_convidado
BEFORE INSERT ON inscricoes
WHEN (SELECT tipo FROM pessoas WHERE id = NEW.pessoa_id) <> 'convidado'
BEGIN
    SELECT RAISE(ABORT, 'somente convidados podem se inscrever');
END;
