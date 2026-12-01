from contextlib import contextmanager
from pathlib import Path
import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

SCHEMA = Path(__file__).with_name("schema.sql")

class Db:
    def __init__(self, dsn: str, max_size: int = 4):
        self.pool = ConnectionPool(dsn, min_size=1, max_size=max_size, open=True,
                                   kwargs={"row_factory": dict_row, "prepare_threshold": None})

    @contextmanager
    def conn(self):
        with self.pool.connection() as c:
            yield c

    def migrate(self):
        with self.conn() as c:
            c.execute(SCHEMA.read_text())

    def one(self, sql, params=None):
        with self.conn() as c:
            return c.execute(sql, params).fetchone()

    def all(self, sql, params=None):
        with self.conn() as c:
            return c.execute(sql, params).fetchall()

    def exec(self, sql, params=None) -> int:
        with self.conn() as c:
            return c.execute(sql, params).rowcount
