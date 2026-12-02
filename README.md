# HelpDesk — Grupo 3

Sistema de registo e acompanhamento de incidentes de TI. Continuação do trabalho do CVDA (PL01–PL06).

| Camada | Tecnologia | Onde |
|---|---|---|
| Frontend (o que se vê) | HTML + CSS (templates Jinja) | `templates/`, `static/estilo.css` |
| Backend (rotas e sessão) | Python + Flask | `app.py` |
| Lógica (regras de negócio) | Python | `logica.py` |
| Dados | MySQL (com Docker) ou SQLite (sem Docker) | `bd/schema.sql`, `bd/db.py` |
| Contentores | Docker Compose: MySQL + app + Adminer | `compose.yaml`, `Dockerfile` |

## Como abrir com Docker (MySQL)
Precisa do **Docker Desktop** instalado e aberto. Na pasta do projeto, num terminal:
```
docker compose up --build
```
| O quê | Onde |
|---|---|
| Site | http://localhost:5000 · entrar com **U001 / admin** |
| Ver as tabelas (Adminer) | http://localhost:8080 · Sistema **MySQL**, Servidor **bd**, Utilizador **helpdesk**, Palavra-passe **helpdesk**, Base de dados **helpdesk** · o menu «Esquema da base de dados» desenha as tabelas e as ligações |
| MySQL Workbench (opcional) | localhost, porta **3307**, utilizador **helpdesk** / **helpdesk** |

- **Parar:** Ctrl+C, ou `docker compose down` (os dados ficam guardados).
- **Começar do zero:** `docker compose down -v` (apaga a base de dados) e depois `docker compose up` outra vez.
- **Mudar código:** gravar e F5 no browser; o código do PC está ligado ao contentor.

## Como abrir sem Docker (SQLite)
- **No VS Code:** abrir o `app.py` e carregar no ▶ (canto superior direito). O browser abre sozinho.
- **Sem VS Code:** duplo clique em `iniciar.bat` (na 1.ª vez instala o Flask).
- **Parar:** Ctrl+C no terminal, ou fechar a janela preta.
- **Ao mudar código:** gravar (Ctrl+S) e carregar F5 no browser. O servidor recarrega sozinho.
- **Começar do zero:** em Contas → «Começar do zero», ou duplo clique em `comecar_do_zero.bat` com a app parada.

**Vários perfis ao mesmo tempo:** cada separador do browser tem a sua sessão. Pode ter o Rui num separador e a Marta noutro; o reload não troca a pessoa e o «Sair» só sai naquele separador.

**Primeira entrada:** utilizador **`U001`**, palavra-passe **`admin`** (o administrador).
O administrador cria as outras contas (U002, U003…) em **Contas**.

**Dados de demonstração:** em Contas → «Carregar dados de demonstração». Todas as palavras-passe são `1234`:
U001 Carla (Administrador) · U002 Ana, U003 Pedro (Colaborador) · U004 Rui (Responsável) · U005 Marta, U006 Roberto (Técnico).
«Começar do zero» volta a deixar só o administrador.

## Como funciona um pedido
1. O browser pede uma página (ex.: `/incidentes/novo`).
2. `app.py` tem a **rota** correspondente: verifica quem está ligado e se o perfil pode lá entrar.
3. Se for um formulário, chama uma função do `logica.py` (ex.: `registar_incidente`). Se uma regra falhar, volta uma mensagem de erro e nada é gravado.
4. A rota mostra o **template** HTML com os dados.

## Onde mudar o quê
| Quero… | Ficheiro |
|---|---|
| mudar textos, campos ou botões de um ecrã | `templates/<ecrã>.html` |
| mudar cores e aspeto | `static/estilo.css` (cores no topo, em `:root`) |
| mudar uma regra | `logica.py` |
| mudar quem pode ver o quê | `app.py` (`@requer(...)` em cada rota) |
| acrescentar categoria, departamento ou prioridade | listas no topo de `logica.py` (+ `bd/schema.sql`) |
| mudar os dados de demonstração | `dados/demo/*.csv` |

## Estado
- ✅ Entrar/sair, gerir contas, dados de demonstração
- ✅ Colaborador: registar incidente, os meus incidentes, detalhe com histórico
- ✅ Responsável: dashboard com contadores e filtros, atribuir/reatribuir (e ajustar prioridade), agendar/reagendar recolha, agendar entrega
- ✅ Técnico: os meus incidentes, registar intervenção, resolver com solução, material, indicar recolha, resultado da recolha/entrega

## Testar o fluxo completo (do zero)
1. **U001 / admin** → Contas: criar um Colaborador, um Responsável e dois Técnicos.
2. **Colaborador** → Novo incidente.
3. **Responsável** → Atribuir (pode ajustar a prioridade).
4. **Técnico** → Abrir → Registar intervenção (passa a «Em curso») e marcar «Necessita recolha».
5. **Responsável** → Agendar recolha. **Técnico** → «Não realizado». **Responsável** → Reagendar. **Técnico** → «Realizado».
6. **Responsável** → Reatribuir ao outro técnico (o histórico fica).
7. **Técnico 2** → tentar «Resolvido» sem solução (bloqueado) → com solução e material → Resolvido.
8. **Responsável** → Agendar entrega. **Técnico 2** → «Realizado».
9. **Colaborador** → Ver: estado, histórico completo, recolhas, entrega, material e solução.
