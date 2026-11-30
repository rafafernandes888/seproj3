"""
BASE DE DADOS (SQLite — um único ficheiro: bd/helpdesk.db)
- ligar():        abre a ligação (usar sempre com "with ligar() as con:")
- preparar_bd():  na primeira vez cria as tabelas e a conta do administrador (U001 / admin)
- repor(demo):    apaga tudo; com demo=True carrega os dados de demonstração (pasta dados/demo)
"""
import csv
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from werkzeug.security import generate_password_hash

PASTA = Path(__file__).resolve().parent.parent
FICHEIRO_BD = PASTA / "bd" / "helpdesk.db"
SCHEMA = PASTA / "bd" / "schema.sql"
DEMO = PASTA / "dados" / "demo"

# A ordem importa: primeiro as tabelas que as outras referenciam
TABELAS = ["utilizador", "incidente", "intervencao", "agendamento", "material"]


@contextmanager
def ligar():
    """Abre a BD; no fim grava (commit) e fecha. Se houver erro, desfaz tudo (rollback)."""
    con = sqlite3.connect(FICHEIRO_BD)
    con.row_factory = sqlite3.Row            # permite ler linha["coluna"]
    con.execute("PRAGMA foreign_keys = ON")  # obriga a respeitar as chaves estrangeiras
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def preparar_bd():
    """Se a BD ainda não existe, cria-a vazia (só com o administrador)."""
    with ligar() as con:
        existe = con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='utilizador'").fetchone()
    if not existe:
        repor(demo=False)


def repor(demo=False):
    with ligar() as con:
        con.execute("PRAGMA foreign_keys = OFF")
        for tabela in reversed(TABELAS):
            con.execute(f"DROP TABLE IF EXISTS {tabela}")
        con.executescript(SCHEMA.read_text(encoding="utf-8"))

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
