import threading

import streamlit as st
from langgraph.checkpoint.postgres import PostgresSaver

from scr.infra.infra_postgres_db import create_connection_pool
from scr.infra.infra_user_db import init_user_tables

_init_lock = threading.Lock()


def init_database(pool):
    """Cria as tabelas do checkpointer e dos usuários da aplicação (idempotente)."""
    PostgresSaver(pool).setup()
    init_user_tables(pool)


@st.cache_resource(show_spinner=False)
def get_pool():
    """Pool de conexões compartilhado pelo processo do servidor (criado uma única vez)."""
    with _init_lock:
        pool = create_connection_pool()
        try:
            init_database(pool)
        except Exception:
            pool.close()
            raise
    return pool
