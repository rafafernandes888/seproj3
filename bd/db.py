"""
BASE DE DADOS
- Com Docker (docker compose up): usa MySQL. O compose.yaml define a variável MYSQL_HOST.
- Sem Docker (iniciar.bat / ▶ no VS Code): usa SQLite, um ficheiro em bd/helpdesk.db.
O resto da aplicação não sabe qual está a usar: escreve sempre o SQL com ? nos parâmetros.

- ligar():        abre a ligação (usar sempre com "with ligar() as con:")
- preparar_bd():  na primeira vez cria as tabelas e a conta do administrador (U001 / admin)
- repor(demo):    apaga tudo; com demo=True carrega os dados de demonstração (pasta dados/demo)
"""
import csv
import os
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

from werkzeug.security import generate_password_hash

PASTA = Path(__file__).resolve().parent.parent
FICHEIRO_BD = PASTA / "bd" / "helpdesk.db"
SCHEMA = PASTA / "bd" / "schema.sql"
DEMO = PASTA / "dados" / "demo"

# A ordem importa: primeiro as tabelas que as outras referenciam
TABELAS = ["utilizador", "incidente", "intervencao", "agendamento", "material"]

MYSQL = os.environ.get("MYSQL_HOST")   # definido no compose.yaml → usa MySQL


class LigacaoMySQL:
    """Faz o MySQL aceitar o mesmo código do SQLite: con.execute(sql com ?, parâmetros)."""

    def __init__(self, con):
        self.con = con

    def execute(self, sql, parametros=()):
        cursor = self.con.cursor()
        cursor.execute(sql.replace("?", "%s"), parametros)
        return cursor

    def executemany(self, sql, linhas):
        cursor = self.con.cursor()
        cursor.executemany(sql.replace("?", "%s"), linhas)
        return cursor


def _abrir_mysql():
    import pymysql   # só é preciso com Docker

    for tentativa in range(30):   # o MySQL pode demorar uns segundos a arrancar
        try:
            return pymysql.connect(
                host=MYSQL,
                user=os.environ["MYSQL_USER"],
                password=os.environ["MYSQL_PASSWORD"],
                database=os.environ["MYSQL_DATABASE"],
                charset="utf8mb4",
                cursorclass=pymysql.cursors.DictCursor,
            )
        except pymysql.err.OperationalError:
            time.sleep(2)
    raise RuntimeError("Não foi possível ligar ao MySQL.")


@contextmanager
def ligar():
    """Abre a BD; no fim grava (commit) e fecha. Se houver erro, desfaz tudo (rollback)."""
    if MYSQL:
        con = _abrir_mysql()
        ligacao = LigacaoMySQL(con)
    else:
        con = sqlite3.connect(FICHEIRO_BD)
        con.row_factory = sqlite3.Row            # permite ler linha["coluna"]
        con.execute("PRAGMA foreign_keys = ON")  # o SQLite só respeita as chaves estrangeiras com isto
        ligacao = con
    try:
        yield ligacao
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def _comandos_do_schema():
    """Lê o schema.sql e separa-o em comandos. No MySQL, AUTOINCREMENT escreve-se AUTO_INCREMENT."""
    texto = SCHEMA.read_text(encoding="utf-8")
    if MYSQL:
        texto = texto.replace("AUTOINCREMENT", "AUTO_INCREMENT")
    comandos = []
    for comando in texto.split(";"):
        linhas = [linha.strip() for linha in comando.splitlines()]
        if any(linha and not linha.startswith("--") for linha in linhas):   # ignora pedaços só com comentários
            comandos.append(comando)
    return comandos


def preparar_bd():
    """Se as tabelas ainda não existem, cria-as vazias (só com o administrador)."""
    with ligar() as con:
        if MYSQL:
            existe = con.execute("SHOW TABLES LIKE 'utilizador'").fetchone()
        else:
            existe = con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='utilizador'").fetchone()
    if not existe:
        repor(demo=False)


def repor(demo=False):
    with ligar() as con:
        con.execute("SET FOREIGN_KEY_CHECKS = 0" if MYSQL else "PRAGMA foreign_keys = OFF")
        for tabela in reversed(TABELAS):
            con.execute(f"DROP TABLE IF EXISTS {tabela}")
        for comando in _comandos_do_schema():
            con.execute(comando)
        con.execute("SET FOREIGN_KEY_CHECKS = 1" if MYSQL else "PRAGMA foreign_keys = ON")

        if not demo:
            con.execute(
                "INSERT INTO utilizador (nome, email, perfil, departamento, palavra_passe) VALUES (?, ?, ?, ?, ?)",
                ("Administrador", "admin@empresa.pt", "Administrador", "TI", generate_password_hash("admin")),
            )
            return

        for tabela in TABELAS:
            with open(DEMO / f"{tabela}.csv", encoding="utf-8") as f:
                linhas = list(csv.DictReader(f))
            if not linhas:
                continue
            if tabela == "utilizador":   # no CSV a palavra-passe está em texto; na BD fica cifrada
                for linha in linhas:
                    linha["palavra_passe"] = generate_password_hash(linha["palavra_passe"])
            colunas = list(linhas[0].keys())
            sql = f"INSERT INTO {tabela} ({', '.join(colunas)}) VALUES ({', '.join('?' * len(colunas))})"
            con.executemany(sql, [[valor or None for valor in linha.values()] for linha in linhas])
