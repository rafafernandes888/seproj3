-- =====================================================================
-- HelpDesk — Grupo 3 · Esquema da base de dados (SQLite)
-- Baseado no modelo da PL04, com as simplificações de docs/decisoes.md
-- =====================================================================

-- Quem usa o sistema. O perfil diz o que cada um pode fazer.
-- O username é o próprio id com formato U001, U002… (não precisa de coluna própria).
CREATE TABLE utilizador (
    id_utilizador INTEGER PRIMARY KEY AUTOINCREMENT,
    nome          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    perfil        TEXT NOT NULL CHECK (perfil IN ('Colaborador', 'Técnico', 'Responsável', 'Administrador')),
    departamento  TEXT,
    palavra_passe TEXT NOT NULL,            -- guardada cifrada (hash), nunca em texto
    ativo         INTEGER NOT NULL DEFAULT 1 CHECK (ativo IN (0, 1))
);

-- O centro de tudo: o problema registado pelo colaborador.
CREATE TABLE incidente (
    id_incidente      INTEGER PRIMARY KEY AUTOINCREMENT,
    id_colaborador    INTEGER NOT NULL REFERENCES utilizador(id_utilizador),
    id_tecnico        INTEGER REFERENCES utilizador(id_utilizador),        -- vazio até ser atribuído
    titulo            TEXT NOT NULL,
    descricao         TEXT NOT NULL,
    categoria         TEXT NOT NULL CHECK (categoria IN ('Hardware', 'Software', 'Rede', 'Acessos', 'Outro')),
    departamento      TEXT NOT NULL,
    prioridade        TEXT NOT NULL CHECK (prioridade IN ('Baixa', 'Média', 'Alta')),
    estado            TEXT NOT NULL DEFAULT 'Aberto' CHECK (estado IN ('Aberto', 'Em curso', 'Resolvido')),
    data_hora_registo TEXT NOT NULL,
    necessita_recolha INTEGER NOT NULL DEFAULT 0 CHECK (necessita_recolha IN (0, 1)),   -- 0 = Não, 1 = Sim
    solucao           TEXT
);

-- Histórico: tudo o que acontece ao incidente fica aqui, com data/hora e autor.
CREATE TABLE intervencao (
    id_intervencao INTEGER PRIMARY KEY AUTOINCREMENT,
    id_incidente   INTEGER NOT NULL REFERENCES incidente(id_incidente),
    id_utilizador  INTEGER NOT NULL REFERENCES utilizador(id_utilizador),
    data_hora      TEXT NOT NULL,
    descricao      TEXT NOT NULL,
    estado_novo    TEXT CHECK (estado_novo IN ('Aberto', 'Em curso', 'Resolvido'))   -- só se o estado mudou
);

-- Recolhas e entregas de equipamento (sempre ligadas a um incidente).
CREATE TABLE agendamento (
    id_agendamento       INTEGER PRIMARY KEY AUTOINCREMENT,
    id_incidente         INTEGER NOT NULL REFERENCES incidente(id_incidente),
    id_responsavel       INTEGER NOT NULL REFERENCES utilizador(id_utilizador),
    tipo                 TEXT NOT NULL CHECK (tipo IN ('Recolha', 'Entrega')),
    data_hora_prevista   TEXT NOT NULL,
    estado               TEXT NOT NULL DEFAULT 'Agendado' CHECK (estado IN ('Agendado', 'Realizado', 'Não realizado')),
    data_hora_realizacao TEXT
);

-- Material usado pelo técnico num incidente.
CREATE TABLE material (
    id_material  INTEGER PRIMARY KEY AUTOINCREMENT,
    id_incidente INTEGER NOT NULL REFERENCES incidente(id_incidente),
    nome         TEXT NOT NULL,
    quantidade   INTEGER NOT NULL CHECK (quantidade > 0)
);
