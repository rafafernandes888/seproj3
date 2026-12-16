# Ligação ao MySQL. Usar: with ligar() as con: con.execute(sql, valores)
import os
import time
from contextlib import contextmanager

import pymysql


class Ligacao:
    def __init__(self, con):
        self.con = con

    def execute(self, sql, parametros=()):
        cursor = self.con.cursor()
        cursor.execute(sql, parametros)
        return cursor


def _abrir():
    for _ in range(30):   # o MySQL pode demorar uns segundos a arrancar
        try:
            return pymysql.connect(
                host=os.environ["MYSQL_HOST"],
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
    con = _abrir()
    try:
        yield Ligacao(con)
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()
