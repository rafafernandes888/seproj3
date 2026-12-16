# HelpDesk

Este repositório contém o projeto desenvolvido no módulo **SEPROJ** (Academias Natixis · CESAE, 2026), no seguimento do trabalho de **CVDA** (PL01–PL06). O objetivo é uma aplicação para **registar e acompanhar incidentes de TI**: o colaborador regista o problema, o responsável atribui-o a um técnico, o técnico trata-o (com recolha e entrega do equipamento quando é preciso) e o colaborador acompanha tudo até ao fim.

## 📁 Estrutura do projeto

```text
HelpDesk_G3/
├── app.py              # Servidor Flask: páginas (rotas) e permissões por perfil
├── logica.py           # Regras de negócio (único ficheiro que grava na base de dados)
├── bd/
│   ├── schema.sql      # Criação das 5 tabelas e da conta do administrador
│   ├── dados_demo.sql  # Dados fictícios para demonstração
│   └── db.py           # Ligação ao MySQL
├── templates/          # Páginas HTML (uma por ecrã)
├── static/estilo.css   # Estilo, com as cores dos wireframes
├── docs/               # Relatório do projeto e diagrama do modelo de dados
├── testes/             # Testes unitários (test_logica.py) e prints dos testes
├── gestao/             # Backlog em Excel (backlog.xlsx) e imagem do quadro Kanban (quadro.png)
├── apresentacao/       # Slides, PowerPoint, vídeo da apresentação e vídeo da demo
├── compose.yaml        # Serviços Docker: MySQL, aplicação e Adminer
├── Dockerfile          # Imagem da aplicação
└── requirements.txt    # Dependências Python
```

## 🎬 Vídeo da demonstração

Depois da apresentação, acrescentámos um vídeo da demonstração para facilitar a avaliação: assim é possível ver o projeto a funcionar sem instalar nada. Está em `apresentacao/Demo_HelpDesk_G3.mp4` e tem 4 minutos com o fluxo completo: a Ana regista o pedido, o Rui atribui-o à Marta, a recolha falha e é reagendada, a Marta resolve e entrega, e a Ana vê o percurso até ao fim.

## 🚀 Como arrancar

É preciso ter o **Docker Desktop** instalado e aberto.

Na pasta do projeto:

```sh
docker compose up --build
```

Na primeira vez, o MySQL cria as tabelas e carrega os dados fictícios sozinho. Quando aparecer `Running on http://0.0.0.0:5000`, a aplicação está pronta:

| Serviço | Endereço |
|---------|----------|
| Aplicação | http://localhost:5000 |
| Adminer (ver as tabelas) | http://localhost:8080 |

Para entrar como **administrador**: utilizador `U001`, palavra-passe `admin`. As outras contas estão em [Contas de teste](#-contas-de-teste).

### Comandos úteis

| Comando | O que faz |
|---------|-----------|
| `docker compose up --build` | Arranca tudo |
| `Ctrl+C` ou `docker compose down` | Para a aplicação (os dados ficam guardados) |
| `docker compose down -v` | Para e apaga a base de dados (para recomeçar do zero) |

## 👤 Contas de teste

| Username | Nome | Perfil | Palavra-passe |
|----------|------|--------|---------------|
| U001 | Administrador | Administrador | `admin` |
| U002 | Ana Silva | Colaborador | `1234` |
| U003 | Pedro Santos | Colaborador | `1234` |
| U004 | Sofia Lopes | Colaborador | `1234` |
| U005 | Rui Costa | Responsável | `1234` |
| U006 | Marta Pereira | Técnico | `1234` |
| U007 | Roberto Pereira | Técnico | `1234` |

> Nota: para ter várias pessoas ligadas ao mesmo tempo, usar uma janela para cada uma: `localhost:5000`, `127.0.0.1:5000` e uma janela anónima (InPrivate).

## 🧭 O que cada perfil faz

| Perfil | Página inicial | Pode fazer |
|--------|----------------|------------|
| Colaborador | Os seus pedidos e o próximo passo de cada um | Registar incidentes e acompanhar o estado, as recolhas, as entregas e a solução |
| Responsável | Painel com contadores e filtros, por urgência | Atribuir ou reatribuir a um técnico, ajustar a prioridade, agendar recolhas e entregas |
| Técnico | Os seus incidentes, com «o que fazer» em cada um | Registar intervenções, pedir recolha, registar material e resolver com a solução |
| Administrador | Contas agrupadas por perfil | Criar, editar e desativar contas |

## ⚡ Percurso rápido de teste

1. **Ana (U002)** regista «O portátil não liga», categoria Hardware, prioridade Alta.
2. **Rui (U005)** atribui o pedido à Marta.
3. **Marta (U006)** regista uma intervenção e pede a recolha do equipamento.
4. **Rui** agenda a recolha; a **Marta** marca-a como realizada.
5. **Marta** resolve o incidente, com a solução escrita e o material usado.
6. **Rui** agenda a entrega; a **Marta** marca-a como realizada.
7. **Ana** vê o pedido resolvido, com a barra de progresso até «Entregue».

## 🧪 Testes

- **Testes manuais:** o fluxo completo foi testado no browser com os quatro perfis; os prints estão em `testes/`.
- **Testes unitários:** `testes/test_logica.py` tem 11 testes automáticos às regras que não precisam da base de dados (formatos, ordenação por prioridade, validação de contas e palavras-passe). Com a aplicação ligada:

```sh
docker compose exec app python -m unittest discover testes -v
```

## 📏 Regras principais

- Um incidente passa sempre por **Aberto → Em curso → Resolvido**.
- Só o **responsável** atribui; só o **técnico atribuído** regista intervenções.
- Só se resolve com a **solução escrita**.
- Sem o equipamento recolhido, o técnico **não avança**.
- Não se agenda para o passado; um reagendamento é sempre **depois** da tentativa anterior; a entrega é sempre **depois** da recolha.
- Cada perfil **só vê** as suas páginas e os seus incidentes.

## 🗄️ Ver a base de dados (Adminer)

Em http://localhost:8080:

| Campo | Valor |
|-------|-------|
| Sistema | MySQL |
| Servidor | `bd` |
| Utilizador | `helpdesk` |
| Palavra-passe | `helpdesk` |
| Base de dados | `helpdesk` |

## 🛠️ Tecnologias

| Camada | Tecnologia |
|--------|------------|
| Frontend | HTML e CSS (templates Jinja) |
| Backend | Python 3.13 e Flask |
| Base de dados | MySQL 8.4 |
| Execução | Docker Compose e Adminer |

## ✍️ Desenvolvido por

**Grupo 3**

- Jorge Fernandes
- Marta Pereira
- Ricardo Fonte
- Roberto Pereira


