import os

import streamlit as st

from constantes import user_thread_id
from scr.ai.llm_interaction import load_agent, load_chat, process_new_user_message, clear_chat_history
from scr.infra.app_resources import get_pool
from scr.ui.auth import require_user

user = require_user()
user_id = user['id']
thread_id = user_thread_id(user_id)

if not os.getenv("OPENAI_API_KEY"):
    st.info(
        "Configure a variável `OPENAI_API_KEY` no arquivo `.env` da raiz do projeto "
        "para conversar com o assistente."
    )
    st.stop()

pool = get_pool()
agent = load_agent(pool, user_id)
load_chat(agent, pool, user_id, thread_id)

user_input = st.chat_input("Type a message...")
query_anime_name = st.query_params.get('anime_name', None)
with st.sidebar:
    if st.button('Clear chat', icon='🗑️️', type='primary', use_container_width=True, key='clear_chat_button'):
        try:
            clear_chat_history(pool, thread_id)
        except Exception as exc:
            st.error(f"Não foi possível limpar o histórico: {exc}")
        else:
            st.rerun()
if user_input:
    process_new_user_message(agent, user_input, user_id, thread_id)
if query_anime_name:
    llm_query = f'Pesquise sobre o anime {query_anime_name} e me diga onde posso assisti-lo.'
    process_new_user_message(agent, llm_query, user_id, thread_id)
    st.query_params.clear()
