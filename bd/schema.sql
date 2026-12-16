-- HelpDesk · Grupo 3 — tabelas (o Docker corre este ficheiro na primeira vez)
SET NAMES utf8mb4;

CREATE TABLE utilizador (
    id_utilizador INT AUTO_INCREMENT PRIMARY KEY,
    nome          VARCHAR(100) NOT NULL,
    email         VARCHAR(150) NOT NULL UNIQUE,
    perfil        VARCHAR(20)  NOT NULL CHECK (perfil IN ('Colaborador', 'Técnico', 'Responsável', 'Administrador')),
    departamento  VARCHAR(50),
    palavra_passe VARCHAR(255) NOT NULL,
    ativo         TINYINT      NOT NULL DEFAULT 1
);

CREATE TABLE incidente (
    id_incidente      INT AUTO_INCREMENT PRIMARY KEY,
    id_colaborador    INT          NOT NULL,
    id_tecnico        INT,
    titulo            VARCHAR(150) NOT NULL,
    descricao         TEXT         NOT NULL,
    categoria         VARCHAR(20)  NOT NULL CHECK (categoria IN ('Hardware', 'Software', 'Rede', 'Acessos', 'Outro')),
    departamento      VARCHAR(50)  NOT NULL,
    prioridade        VARCHAR(10)  NOT NULL CHECK (prioridade IN ('Baixa', 'Média', 'Alta')),
    estado            VARCHAR(20)  NOT NULL DEFAULT 'Aberto' CHECK (estado IN ('Aberto', 'Em curso', 'Resolvido')),
    data_hora_registo VARCHAR(16)  NOT NULL,
    necessita_recolha TINYINT      NOT NULL DEFAULT 0,
    solucao           TEXT,
    FOREIGN KEY (id_colaborador) REFERENCES utilizador (id_utilizador),
    FOREIGN KEY (id_tecnico)     REFERENCES utilizador (id_utilizador)
);

-- histórico do incidente
CREATE TABLE intervencao (
    id_intervencao INT AUTO_INCREMENT PRIMARY KEY,
    id_incidente   INT         NOT NULL,
    id_utilizador  INT         NOT NULL,
    data_hora      VARCHAR(16) NOT NULL,
    descricao      TEXT        NOT NULL,
    estado_novo    VARCHAR(20),
    FOREIGN KEY (id_incidente)  REFERENCES incidente (id_incidente),
    FOREIGN KEY (id_utilizador) REFERENCES utilizador (id_utilizador)
);

CREATE TABLE agendamento (
    id_agendamento       INT AUTO_INCREMENT PRIMARY KEY,
    id_incidente         INT         NOT NULL,
    id_responsavel       INT         NOT NULL,
    tipo                 VARCHAR(10) NOT NULL CHECK (tipo IN ('Recolha', 'Entrega')),
    data_hora_prevista   VARCHAR(16) NOT NULL,
    estado               VARCHAR(20) NOT NULL DEFAULT 'Agendado' CHECK (estado IN ('Agendado', 'Realizado', 'Não realizado')),
    data_hora_realizacao VARCHAR(16),
    FOREIGN KEY (id_incidente)   REFERENCES incidente (id_incidente),
    FOREIGN KEY (id_responsavel) REFERENCES utilizador (id_utilizador)
);

CREATE TABLE material (
    id_material  INT AUTO_INCREMENT PRIMARY KEY,
    id_incidente INT          NOT NULL,
    nome         VARCHAR(100) NOT NULL,
    quantidade   INT          NOT NULL CHECK (quantidade > 0),
    FOREIGN KEY (id_incidente) REFERENCES incidente (id_incidente)
);

-- administrador inicial: U001 / admin
INSERT INTO utilizador (nome, email, perfil, departamento, palavra_passe) VALUES
('Administrador', 'admin@empresa.pt', 'Administrador', 'TI',
 'scrypt:32768:8:1$S5Hmu3lVBP1XlRpq$1823481f5bb8171f75d3e6790448b61e01d13c74392a1562ef33e36b36ec7448a5a8070b7f29a48f1cf31c8a5cbeffdbc0b4f13bc5ffced8c442a8199b227d75');
