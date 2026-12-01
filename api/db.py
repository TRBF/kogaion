from contextlib import contextmanager
from pathlib import Path
import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

SCHEMA = Path(__file__).with_name("schema.sql")
MIGRATE_LOCK = 727272  # advisory lock key: two replicas starting together must not race on CREATE EXTENSION/TABLE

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
            # transaction-scoped, so it is released on commit or rollback and never leaks into the pool
            c.execute("SELECT pg_advisory_xact_lock(%s)", (MIGRATE_LOCK,))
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
