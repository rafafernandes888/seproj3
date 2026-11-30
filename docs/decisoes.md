# Decisões tomadas (e porquê)

Partimos do trabalho do CVDA (PL01–PL06) e do enunciado do projeto. Quando simplificámos, explicamos porquê.

| # | Decisão | Porquê |
|---|---|---|
| D1 | **Python + Streamlit + SQLite** | Uma só linguagem para ecrãs, lógica e dados; código curto e legível que os 4 conseguem explicar; abre com duplo clique; BD real num único ficheiro. |
| D2 | Incidente ganha **título, departamento e prioridade** | Pedido no enunciado do projeto. A prioridade já estava prevista para a v2 no pitch. |
| D3 | **Um só UTILIZADOR com o campo `perfil`** (em vez das 4 tabelas «é um» da PL04) | Os perfis não têm dados próprios; uma coluna chega e o código fica mais simples. |
| D4 | **Entrada escolhendo o utilizador** (sem palavra-passe) | A autenticação não faz parte do fluxo pedido; é igual em qualquer sistema (já o dissemos no pitch). |
| D5 | O **histórico (INTERVENCAO)** guarda tudo: registo, atribuições, intervenções, agendamentos e resultados; tem id próprio | O enunciado pede o histórico de todas as alterações. A chave id_incidente + timestamp podia repetir-se no mesmo minuto. |
| D6 | **Recolha, reagendamento, entrega, material e reatribuição implementados** como no TO BE | São as decisões que defendemos no CVDA (sugestões do professor). |
| D7 | **Entrega só depois de Resolvido e com recolha realizada** | Só faz sentido entregar um equipamento que foi recolhido e já está arranjado. |
| D8 | Regras todas em `logica.py`; ecrãs não escrevem na BD | Arquitetura em 3 camadas da PL05. |
| D9 | Contador «Recolhas por reagendar» em vez de «Recolha não realizada» | Mostra o que o responsável ainda tem de fazer. |

_Acrescentar aqui novas decisões à medida que forem tomadas._
