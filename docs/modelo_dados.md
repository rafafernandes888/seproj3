# Modelo de dados

Versão simplificada da PL04 (9 entidades → 5 tabelas). Em SQL: `bd/schema.sql`.
O diagrama abaixo é texto (Mermaid): para mudar uma tabela ou ligação, edita-se aqui e o desenho atualiza.

```mermaid
erDiagram
  UTILIZADOR ||--o{ INCIDENTE : "regista (colaborador)"
  UTILIZADOR |o--o{ INCIDENTE : "trata (técnico)"
  INCIDENTE ||--o{ INTERVENCAO : tem
  UTILIZADOR ||--o{ INTERVENCAO : faz
  INCIDENTE ||--o{ AGENDAMENTO : tem
  UTILIZADOR ||--o{ AGENDAMENTO : "agenda (responsável)"
  INCIDENTE ||--o{ MATERIAL : usa

  UTILIZADOR {
    int id_utilizador PK
    text nome
    text email
    text perfil "Colaborador, Técnico, Responsável, Administrador"
    text departamento
    text palavra_passe "cifrada"
    int ativo
  }
  INCIDENTE {
    int id_incidente PK
    int id_colaborador FK
    int id_tecnico FK "vazio até ser atribuído"
    text titulo
    text descricao
    text categoria
    text departamento
    text prioridade "Baixa, Média, Alta"
    text estado "Aberto, Em curso, Resolvido"
    text data_hora_registo
    int necessita_recolha
    text solucao
  }
  INTERVENCAO {
    int id_intervencao PK
    int id_incidente FK
    int id_utilizador FK
    text data_hora
    text descricao
    text estado_novo "só se mudou"
  }
  AGENDAMENTO {
    int id_agendamento PK
    int id_incidente FK
    int id_responsavel FK
    text tipo "Recolha, Entrega"
    text data_hora_prevista
    text estado "Agendado, Realizado, Não realizado"
    text data_hora_realizacao
  }
  MATERIAL {
    int id_material PK
    int id_incidente FK
    text nome
    int quantidade
  }
```

## Como ler
- `||--o{` = **um para muitos**: um utilizador regista muitos incidentes; um incidente tem muitas intervenções, agendamentos e materiais.
- `|o--o{` = o lado do incidente pode ficar **vazio**: o técnico só existe depois de atribuído.
- **PK** = chave primária · **FK** = chave estrangeira (aponta para outra tabela).

## Diferenças para a PL04
- COLABORADOR, TECNICO, RESPONSAVEL e ADMINISTRADOR → coluna `perfil` em UTILIZADOR (não têm dados próprios).
- INCIDENTE: + `titulo`, `departamento`, `prioridade` (pedidos no enunciado).
- INTERVENCAO: id próprio e guarda **todas** as alterações (registo, atribuição, agendamentos), não só as do técnico.
- UTILIZADOR: + `palavra_passe` (cifrada) e `ativo`; saiu a FK `id_administrador` (não é usada no fluxo).
