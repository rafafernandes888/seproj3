"""
BASE DE DADOS
- ligar(): abre a ligação ao ficheiro bd/helpdesk.db (usar sempre com "with ligar() as con:")
- preparar_bd(): na primeira vez cria as tabelas (schema.sql) e carrega os dados de teste (pasta dados/)
"""
import csv
import sqlite3
from contextlib import contextmanager
from pathlib import Path

PASTA = Path(__file__).resolve().parent.parent
FICHEIRO_BD = PASTA / "bd" / "helpdesk.db"
SCHEMA = PASTA / "bd" / "schema.sql"
DADOS = PASTA / "dados"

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


def preparar_bd(repor=False):
    """Cria as tabelas se ainda não existirem. Com repor=True apaga tudo e volta aos dados de teste."""
    with ligar() as con:
        ja_existe = con.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'incidente'"
        ).fetchone()
        if ja_existe and not repor:
            return
        con.execute("PRAGMA foreign_keys = OFF")
        for tabela in reversed(TABELAS):
            con.execute(f"DROP TABLE IF EXISTS {tabela}")
        con.executescript(SCHEMA.read_text(encoding="utf-8"))
        for tabela in TABELAS:
            with open(DADOS / f"{tabela}.csv", encoding="utf-8") as f:
                linhas = list(csv.DictReader(f))
            if not linhas:
                continue
            colunas = list(linhas[0].keys())
            sql = f"INSERT INTO {tabela} ({', '.join(colunas)}) VALUES ({', '.join('?' * len(colunas))})"
            # células vazias no CSV passam a NULL na BD
            con.executemany(sql, [[valor or None for valor in linha.values()] for linha in linhas])
