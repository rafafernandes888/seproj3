# Modelo de dados

Versão simplificada da PL04 (9 entidades → 5 tabelas). Esquema completo em `bd/schema.sql`.

| Tabela | Campos |
|---|---|
| **UTILIZADOR** | id_utilizador (PK), nome, email, perfil [Colaborador / Técnico / Responsável / Administrador], departamento |
| **INCIDENTE** | id_incidente (PK), id_colaborador (FK), id_tecnico (FK, vazio até ser atribuído), titulo, descricao, categoria, departamento, prioridade, estado [Aberto / Em curso / Resolvido], data_hora_registo, necessita_recolha [0/1], solucao |
| **INTERVENCAO** (histórico) | id_intervencao (PK), id_incidente (FK), id_utilizador (FK), data_hora, descricao, estado_novo (só se mudou) |
| **AGENDAMENTO** | id_agendamento (PK), id_incidente (FK), id_responsavel (FK), tipo [Recolha / Entrega], data_hora_prevista, estado [Agendado / Realizado / Não realizado], data_hora_realizacao |
| **MATERIAL** | id_material (PK), id_incidente (FK), nome, quantidade |

## Relações
- UTILIZADOR (colaborador) **regista** INCIDENTE — 1:N
- UTILIZADOR (técnico) **trata** INCIDENTE — 1:N (0..1 do lado do incidente; muda na reatribuição)
- INCIDENTE **tem** INTERVENCAO — 1:N · UTILIZADOR **faz** INTERVENCAO — 1:N
- INCIDENTE **tem** AGENDAMENTO — 1:N · UTILIZADOR (responsável) **agenda** AGENDAMENTO — 1:N
- INCIDENTE **usa** MATERIAL — 1:N

## Diferenças para a PL04
- COLABORADOR, TECNICO, RESPONSAVEL e ADMINISTRADOR → campo `perfil` em UTILIZADOR (D3).
- INCIDENTE: + titulo, departamento, prioridade (D2).
- INTERVENCAO: id próprio e regista todas as alterações, não só as do técnico (D5).
- Deixou de existir a FK id_administrador em UTILIZADOR (quem criou a conta) — não é usada no fluxo.

_Pôr aqui o diagrama atualizado (draw.io)._
