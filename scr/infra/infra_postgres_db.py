from psycopg_pool import ConnectionPool

from constantes import POSTGRES_DB_URI


def create_connection_pool():
    connection_kwargs = {"autocommit": True, "prepare_threshold": 0}
    pool = ConnectionPool(
        conninfo=POSTGRES_DB_URI,
        max_size=20,
        kwargs=connection_kwargs,
        timeout=5,
        check=ConnectionPool.check_connection,
    )
    return pool
