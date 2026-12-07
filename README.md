# HelpDesk — Grupo 3

Registo e acompanhamento de incidentes de TI.

## Arrancar
Com o **Docker Desktop** aberto, na pasta do projeto:
```
docker compose up --build
```
- Site: **http://localhost:5000** · entrar com **U001 / admin**
- Tabelas (Adminer): **http://localhost:8080** · Sistema MySQL · Servidor `bd` · Utilizador e palavra-passe `helpdesk` · Base de dados `helpdesk`
- Parar: `Ctrl+C` ou `docker compose down`
- Recomeçar do zero (apaga a base de dados): `docker compose down -v`

## Estrutura
| Pasta / ficheiro | O que é |
|---|---|
| `app.py` | Servidor Flask: as rotas (endereços do site) e as permissões por perfil |
| `logica.py` | Regras de negócio: tudo o que é gravado passa por aqui |
| `bd/schema.sql` | As 5 tabelas e a conta do administrador (criadas pelo Docker) |
| `bd/db.py` | Ligação ao MySQL |
| `templates/` | Os ecrãs (HTML) |
| `static/estilo.css` | O aspeto (cores dos wireframes) |
| `compose.yaml`, `Dockerfile` | Os contentores: MySQL, app e Adminer |
