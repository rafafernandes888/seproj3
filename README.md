# HelpDesk — Grupo 3

Sistema de registo e acompanhamento de incidentes de TI. Continuação do trabalho do CVDA (PL01–PL06).
Feito em **Python + Streamlit** (ecrãs) **+ SQLite** (base de dados).

## Como abrir
1. Ter o Python instalado e, uma única vez: `python -m pip install streamlit`
2. Duplo clique em **`iniciar.bat`** → a app abre no browser.
3. Escolher com quem se entra (Ana, Rui, Marta…) e clicar **Entrar**.

Para mudar alguma coisa: abrir o ficheiro no VS Code, mudar e gravar (Ctrl+S). A página atualiza sozinha.
No ecrã de entrada, **Repor dados de teste** volta tudo ao início.

## O fluxo (a história da Ana)
| # | Quem | O que faz | Onde |
|---|---|---|---|
| 1 | **Ana** (Colaborador) | Regista «O portátil não liga» → fica **Aberto** | Ecrã 1 · Novo incidente |
| 2 | **Rui** (Responsável) | Atribui o incidente à Marta | Ecrã 2 · Dashboard |
| 3 | **Marta** (Técnico) | Regista intervenções → passa a **Em curso**; indica que precisa de recolha | Ecrã 3 · Detalhe |
| 4 | **Rui** | Agenda a recolha | Ecrã 2 |
| 5 | **Marta** | Recolha **Não realizada** (a Ana não estava) → o Rui **reagenda** | Ecrã 3 / Ecrã 2 |
| 6 | **Rui** | A Marta falta → **reatribui** ao Roberto (o histórico fica) | Ecrã 2 |
| 7 | **Roberto** (Técnico) | Tenta resolver sem solução → **bloqueado**. Escreve a solução e o material → **Resolvido** | Ecrã 3 |
| 8 | **Rui** | Agenda a entrega do equipamento | Ecrã 2 |
| 9 | **Ana** | Vê tudo: estado, histórico, recolhas, entrega e solução | Os meus incidentes |

Os dados de teste já trazem incidentes em todos os estados para mostrar cada passo.

## Como o código está organizado (3 camadas, como na PL05)
```
app.py              → início: escolhe o ecrã conforme o perfil de quem entrou
ecras/              → APRESENTAÇÃO: o que se vê
   entrar.py           ecrã de entrada
   colaborador.py      os meus incidentes + Ecrã 1 (novo incidente)
   responsavel.py      Ecrã 2 (dashboard, atribuir, agendar)
   tecnico.py          os meus incidentes do técnico
   detalhe.py          Ecrã 3 (detalhe, intervenção, resultado da recolha)
   administrador.py    gerir contas
   estilo.py           cores, barra de topo, peças comuns
logica.py           → LÓGICA: todas as regras de negócio (RNG01–RNG06)
bd/                 → DADOS
   schema.sql          as 5 tabelas
   db.py               ligar à BD e carregar os dados de teste
dados/*.csv         → dados de teste (podem ser editados no Excel)
```
**Regra de ouro:** os ecrãs nunca escrevem na base de dados — chamam funções do `logica.py`.
Se uma regra falha, a função devolve uma mensagem de erro e nada é gravado.

## Onde mudar o quê
| Quero… | Ficheiro |
|---|---|
| mudar um texto, botão ou campo de um ecrã | `ecras/<perfil>.py` |
| mudar cores ou aspeto | `ecras/estilo.py` |
| mudar uma regra (ex.: o que bloqueia) | `logica.py` |
| acrescentar uma categoria, departamento ou prioridade | listas no topo de `logica.py` (+ `bd/schema.sql`) |
| mudar os dados de teste | `dados/*.csv` → depois «Repor dados de teste» |

## Outras pastas
`docs/` decisões, modelo de dados, instruções, registo de IA · `gestao/` backlog e diário · `testes/` casos de teste · `apresentacao/` slides.
