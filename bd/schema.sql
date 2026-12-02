-- =====================================================================
-- HelpDesk - Grupo 3 · Esquema da base de dados
-- Funciona em MySQL (Docker) e em SQLite (sem Docker).
-- Ver o diagrama em docs/modelo_dados.md
-- Regra deste ficheiro: cada comando acaba em ponto e vírgula, e os comentários não levam ponto e vírgula.
-- =====================================================================

-- Quem usa o sistema. O perfil diz o que cada um pode fazer.
-- O username é o próprio id com o formato U001, U002…
CREATE TABLE utilizador (
    id_utilizador INTEGER PRIMARY KEY AUTOINCREMENT,
    nome          VARCHAR(100) NOT NULL,
    email         VARCHAR(150) NOT NULL UNIQUE,
    perfil        VARCHAR(20)  NOT NULL CHECK (perfil IN ('Colaborador', 'Técnico', 'Responsável', 'Administrador')),
    departamento  VARCHAR(50),
    palavra_passe VARCHAR(255) NOT NULL,            -- guardada cifrada (hash), nunca em texto
    ativo         INTEGER      NOT NULL DEFAULT 1 CHECK (ativo IN (0, 1))
);

-- O centro de tudo: o problema registado pelo colaborador.
CREATE TABLE incidente (
    id_incidente      INTEGER PRIMARY KEY AUTOINCREMENT,
    id_colaborador    INTEGER      NOT NULL,
    id_tecnico        INTEGER,                        -- vazio até ser atribuído
    titulo            VARCHAR(150) NOT NULL,
    descricao         TEXT         NOT NULL,
    categoria         VARCHAR(20)  NOT NULL CHECK (categoria IN ('Hardware', 'Software', 'Rede', 'Acessos', 'Outro')),
    departamento      VARCHAR(50)  NOT NULL,
    prioridade        VARCHAR(10)  NOT NULL CHECK (prioridade IN ('Baixa', 'Média', 'Alta')),
    estado            VARCHAR(20)  NOT NULL DEFAULT 'Aberto' CHECK (estado IN ('Aberto', 'Em curso', 'Resolvido')),
    data_hora_registo VARCHAR(16)  NOT NULL,          -- 'AAAA-MM-DD HH:MM'
    necessita_recolha INTEGER      NOT NULL DEFAULT 0 CHECK (necessita_recolha IN (0, 1)),
    solucao           TEXT,
    FOREIGN KEY (id_colaborador) REFERENCES utilizador (id_utilizador),
    FOREIGN KEY (id_tecnico)     REFERENCES utilizador (id_utilizador)
);

-- Histórico: tudo o que acontece ao incidente fica aqui, com data/hora e autor.
CREATE TABLE intervencao (
    id_intervencao INTEGER PRIMARY KEY AUTOINCREMENT,
    id_incidente   INTEGER     NOT NULL,
    id_utilizador  INTEGER     NOT NULL,
    data_hora      VARCHAR(16) NOT NULL,
    descricao      TEXT        NOT NULL,
    estado_novo    VARCHAR(20) CHECK (estado_novo IN ('Aberto', 'Em curso', 'Resolvido')),   -- só se o estado mudou
    FOREIGN KEY (id_incidente)  REFERENCES incidente (id_incidente),
    FOREIGN KEY (id_utilizador) REFERENCES utilizador (id_utilizador)
);

-- Recolhas e entregas de equipamento (sempre ligadas a um incidente).
CREATE TABLE agendamento (
    id_agendamento       INTEGER PRIMARY KEY AUTOINCREMENT,
    id_incidente         INTEGER     NOT NULL,
    id_responsavel       INTEGER     NOT NULL,
    tipo                 VARCHAR(10) NOT NULL CHECK (tipo IN ('Recolha', 'Entrega')),
    data_hora_prevista   VARCHAR(16) NOT NULL,
    estado               VARCHAR(20) NOT NULL DEFAULT 'Agendado' CHECK (estado IN ('Agendado', 'Realizado', 'Não realizado')),
    data_hora_realizacao VARCHAR(16),
    FOREIGN KEY (id_incidente)   REFERENCES incidente (id_incidente),
    FOREIGN KEY (id_responsavel) REFERENCES utilizador (id_utilizador)
);

-- Material usado pelo técnico num incidente.
CREATE TABLE material (
    id_material  INTEGER PRIMARY KEY AUTOINCREMENT,
    id_incidente INTEGER      NOT NULL,
    nome         VARCHAR(100) NOT NULL,
    quantidade   INTEGER      NOT NULL CHECK (quantidade > 0),
    FOREIGN KEY (id_incidente) REFERENCES incidente (id_incidente)
);
