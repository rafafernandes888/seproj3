# Decisões tomadas (e porquê)

Partimos do trabalho do CVDA (PL01–PL06) e do enunciado do projeto. Quando simplificámos, explicamos porquê.

| # | Decisão | Porquê |
|---|---|---|
| D1 | **Python + Flask (backend) + HTML/CSS (frontend) + SQLite** | Python fácil de ler e explicar; HTML/CSS dá controlo total do aspeto (igual aos wireframes); é uma app web com backend e frontend (nível opcional) sem a complexidade de React; SQLite não precisa de servidor. Começámos por testar Streamlit, mas o layout era difícil de controlar. React e Go + Docker foram avaliados e postos de lado (mais código, mais peças, sem ganho para o fluxo). |
| D2 | Incidente ganha **título, departamento e prioridade** | Pedido no enunciado do projeto. A prioridade já estava prevista para a v2 no pitch. |
| D3 | **Um só UTILIZADOR com o campo `perfil`** (em vez das 4 tabelas «é um» da PL04) | Os perfis não têm dados próprios; uma coluna chega e o código fica mais simples. |
| D4 | **Login com username U001… e palavra-passe cifrada (hash)**; a BD começa só com o administrador, que cria as contas | Cumpre o RF01/RF02 e o UC07. O username é o próprio id formatado, por isso não precisa de coluna extra. |
| D10 | **Prioridade: o colaborador sugere, o responsável pode ajustar ao atribuir** | O enunciado pede a prioridade no registo; na prática a equipa de TI confirma (o utilizador tende a achar tudo urgente). A alteração fica no histórico. |
| D5 | O **histórico (INTERVENCAO)** guarda tudo: registo, atribuições, intervenções, agendamentos e resultados; tem id próprio | O enunciado pede o histórico de todas as alterações. A chave id_incidente + timestamp podia repetir-se no mesmo minuto. |
| D6 | **Recolha, reagendamento, entrega, material e reatribuição implementados** como no TO BE | São as decisões que defendemos no CVDA (sugestões do professor). |
| D7 | **Entrega só depois de Resolvido e com recolha realizada** | Só faz sentido entregar um equipamento que foi recolhido e já está arranjado. |
| D8 | Regras todas em `logica.py`; ecrãs não escrevem na BD | Arquitetura em 3 camadas da PL05. |
| D9 | Contador «Recolhas por reagendar» em vez de «Recolha não realizada» | Mostra o que o responsável ainda tem de fazer. |

| D11 | **Uma sessão por separador do browser** | Normalmente a sessão é partilhada por todo o browser; para testar e demonstrar o fluxo com várias pessoas ao mesmo tempo, cada separador guarda o seu id (sessionStorage) e o servidor guarda quem entrou em cada um. |
| D12 | **Filtro por departamento** no dashboard e rótulo «O seu departamento» no registo | O departamento é de onde vem o pedido (quem tem o problema), não a equipa que o trata: todos os incidentes são da equipa de TI. |

| D13 | **Docker Compose com MySQL** (+ Adminer para ver as tabelas) | Todos arrancam o projeto da mesma forma com um comando, sem instalar MySQL à mão; a base de dados é um servidor a sério. Frontend e backend ficam no mesmo contentor porque as páginas HTML são geradas pelo Flask. Sem Docker, a app continua a funcionar com SQLite (o mesmo schema.sql serve para os dois). |

| D14 | **Ordem do processo garantida pela app**: depois de indicar a recolha, o técnico só volta a intervir (e só resolve) com a recolha realizada; um reagendamento tem de ser depois da tentativa anterior | Problemas encontrados nos testes do grupo: o técnico resolvia sem ter o equipamento e era possível reagendar para antes da data falhada. Segue a ordem do TO BE: recolha → reparação → resolver → entrega. |
| D15 | **O departamento do incidente vem da conta do colaborador** | É o administrador que define o departamento de cada pessoa; o colaborador não tem de o escolher (nem o pode trocar) ao registar. |

_Acrescentar aqui novas decisões à medida que forem tomadas._
