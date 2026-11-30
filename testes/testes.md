# Testes

Antes de começar: no ecrã de entrada, **Repor dados de teste**.

| ID | Teste | Resultado esperado | Resultado | Correção |
|---|---|---|---|---|
| T01 | Ana regista incidente com todos os campos | Criado em «Aberto», aparece em «Os meus incidentes» | | |
| T02 | Registar sem título ou descrição | Mensagem de erro, nada gravado | | |
| T03 | Ana só vê os seus incidentes | Não vê os do Pedro | | |
| T04 | Rui atribui INC-0002 à Marta | Técnico aparece no incidente e no histórico | | |
| T05 | Marta regista a 1.ª intervenção no INC-0002 | Passa a «Em curso» | | |
| T06 | Marta tenta «Resolvido» sem solução | Bloqueado com mensagem | | |
| T07 | Marta marca «Necessita recolha» | Rui passa a ver «Agendar recolha» | | |
| T08 | Recolha «Não realizado» | Rui vê «Reagendar recolha»; contador «por reagendar» sobe | | |
| T09 | Rui reatribui INC-0001 ao Roberto | Histórico mantém as intervenções da Marta; Marta deixa de o ver | | |
| T10 | Roberto resolve com solução e material | «Resolvido»; solução e material visíveis à Ana | | |
| T11 | Rui agenda entrega do INC-0005 | Entrega aparece no detalhe | | |
| T12 | Tentar agendar entrega de incidente não resolvido | Botão não aparece | | |
| T13 | Carla cria conta com email repetido | Mensagem de erro | | |

Teste automático feito a 30/11/2026: todas as regras confirmadas (ver `docs/registo_IA.md`).
