from psycopg_pool import ConnectionPool

DB_URI = "postgresql://postgres:postgres@localhost:5432/arc?sslmode=disable"


def create_connection_pool():
    connection_kwargs = {"autocommit": True, "prepare_threshold": 0}
    pool = ConnectionPool(conninfo=DB_URI, max_size=20, kwargs=connection_kwargs)
    return pool
