-- Dados fictícios para a demonstração (palavra-passe de todos: 1234)
SET NAMES utf8mb4;

INSERT INTO utilizador (id_utilizador, nome, email, perfil, departamento, palavra_passe) VALUES
(2, 'Ana Silva',       'ana.silva@empresa.pt',       'Colaborador', 'Financeiro',       'scrypt:32768:8:1$MHC0SapxOwI9iN3D$9fee50973b2ac846a79da2a433e24596a4adaac894ddd93022c5b09705ea7c86dd2a13ca9d27f7fa9cd263e03f9f2860e0bf607fdd01bdb91364346f289af311'),
(3, 'Pedro Santos',    'pedro.santos@empresa.pt',    'Colaborador', 'Comercial',        'scrypt:32768:8:1$MHC0SapxOwI9iN3D$9fee50973b2ac846a79da2a433e24596a4adaac894ddd93022c5b09705ea7c86dd2a13ca9d27f7fa9cd263e03f9f2860e0bf607fdd01bdb91364346f289af311'),
(4, 'Sofia Lopes',     'sofia.lopes@empresa.pt',     'Colaborador', 'Recursos Humanos', 'scrypt:32768:8:1$MHC0SapxOwI9iN3D$9fee50973b2ac846a79da2a433e24596a4adaac894ddd93022c5b09705ea7c86dd2a13ca9d27f7fa9cd263e03f9f2860e0bf607fdd01bdb91364346f289af311'),
(5, 'Rui Costa',       'rui.costa@empresa.pt',       'Responsável', 'TI',               'scrypt:32768:8:1$MHC0SapxOwI9iN3D$9fee50973b2ac846a79da2a433e24596a4adaac894ddd93022c5b09705ea7c86dd2a13ca9d27f7fa9cd263e03f9f2860e0bf607fdd01bdb91364346f289af311'),
(6, 'Marta Pereira',   'marta.pereira@empresa.pt',   'Técnico',     'TI',               'scrypt:32768:8:1$MHC0SapxOwI9iN3D$9fee50973b2ac846a79da2a433e24596a4adaac894ddd93022c5b09705ea7c86dd2a13ca9d27f7fa9cd263e03f9f2860e0bf607fdd01bdb91364346f289af311'),
(7, 'Roberto Pereira', 'roberto.pereira@empresa.pt', 'Técnico',     'TI',               'scrypt:32768:8:1$MHC0SapxOwI9iN3D$9fee50973b2ac846a79da2a433e24596a4adaac894ddd93022c5b09705ea7c86dd2a13ca9d27f7fa9cd263e03f9f2860e0bf607fdd01bdb91364346f289af311');

INSERT INTO incidente (id_incidente, id_colaborador, id_tecnico, titulo, descricao, categoria, departamento,
                       prioridade, estado, data_hora_registo, necessita_recolha, solucao) VALUES
(1, 3, NULL, 'Sem acesso à VPN', 'Não consigo ligar à VPN a partir de casa. Dá erro de credenciais.',
    'Acessos', 'Comercial', 'Média', 'Aberto', '2026-12-09 08:55', 0, NULL),
(2, 4, 7, 'O ecrã pisca', 'O monitor pisca de vez em quando, sobretudo de manhã.',
    'Hardware', 'Recursos Humanos', 'Baixa', 'Aberto', '2026-12-09 11:20', 0, NULL),
(3, 4, 6, 'Impressora encrava', 'A impressora do piso 2 encrava sempre que imprimo mais de duas folhas.',
    'Hardware', 'Recursos Humanos', 'Baixa', 'Em curso', '2026-12-04 14:10', 0, NULL),
(4, 3, 7, 'O Outlook não sincroniza', 'O Outlook deixou de receber emails desde ontem.',
    'Software', 'Comercial', 'Média', 'Resolvido', '2026-12-02 09:30', 0,
    'Perfil do Outlook recriado. A sincronização voltou a funcionar.'),
(5, 2, 6, 'Teclado com teclas presas', 'Várias teclas ficam presas e repetem letras.',
    'Hardware', 'Financeiro', 'Média', 'Resolvido', '2026-12-01 10:05', 1,
    'Teclado substituído e testado com a colaboradora.');

INSERT INTO intervencao (id_incidente, id_utilizador, data_hora, descricao, estado_novo) VALUES
(1, 3, '2026-12-09 08:55', 'Incidente registado.', 'Aberto'),
(2, 4, '2026-12-09 11:20', 'Incidente registado.', 'Aberto'),
(2, 5, '2026-12-09 11:40', 'Atribuído a Roberto Pereira.', NULL),
(3, 4, '2026-12-04 14:10', 'Incidente registado.', 'Aberto'),
(3, 5, '2026-12-04 14:25', 'Atribuído a Marta Pereira.', NULL),
(3, 6, '2026-12-04 15:05', 'Limpeza do rolo de alimentação. A testar durante a semana.', 'Em curso'),
(4, 3, '2026-12-02 09:30', 'Incidente registado.', 'Aberto'),
(4, 5, '2026-12-02 09:45', 'Atribuído a Roberto Pereira.', NULL),
(4, 7, '2026-12-02 10:10', 'Análise do perfil de email.', 'Em curso'),
(4, 7, '2026-12-02 11:00', 'Perfil recriado e testado com o colaborador.', 'Resolvido'),
(5, 2, '2026-12-01 10:05', 'Incidente registado.', 'Aberto'),
(5, 5, '2026-12-01 10:20', 'Atribuído a Marta Pereira.', NULL),
(5, 6, '2026-12-01 10:45', 'Teclas danificadas. O teclado tem de ir à oficina.', 'Em curso'),
(5, 6, '2026-12-01 10:46', 'Indicou que é necessária a recolha do equipamento.', NULL),
(5, 5, '2026-12-01 11:00', 'Recolha agendada para 02/12 09:00.', NULL),
(5, 6, '2026-12-02 09:10', 'Recolha realizada.', NULL),
(5, 6, '2026-12-02 15:30', 'Teclado substituído.', 'Resolvido'),
(5, 5, '2026-12-02 16:00', 'Entrega agendada para 03/12 10:00.', NULL),
(5, 6, '2026-12-03 10:15', 'Entrega realizada.', NULL);

INSERT INTO agendamento (id_incidente, id_responsavel, tipo, data_hora_prevista, estado, data_hora_realizacao) VALUES
(5, 5, 'Recolha', '2026-12-02 09:00', 'Realizado', '2026-12-02 09:10'),
(5, 5, 'Entrega', '2026-12-03 10:00', 'Realizado', '2026-12-03 10:15');

INSERT INTO material (id_incidente, nome, quantidade) VALUES
(5, 'Teclado USB', 1);
