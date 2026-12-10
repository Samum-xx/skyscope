"""Создание базы данных sky_db, если её ещё нет."""

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

from config import DB_CONFIG


def create_database_if_missing() -> None:
    """Подключается к служебной базе postgres и создаёт sky_db при отсутствии."""
    params = {k: v for k, v in DB_CONFIG.items() if k != "dbname"}
    conn = psycopg2.connect(dbname="postgres", **params)
    try:
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB_CONFIG["dbname"],))
            if cur.fetchone():
                print(f"База {DB_CONFIG['dbname']} уже существует.")
            else:
                cur.execute(f'CREATE DATABASE {DB_CONFIG["dbname"]}')
                print(f"База {DB_CONFIG['dbname']} создана.")
    finally:
        conn.close()
