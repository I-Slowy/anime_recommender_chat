import streamlit as st

from scr.infra.infra_postgres_db import create_connection_pool
from scr.ai.llm_interaction import load_agent, load_chat, process_new_user_message


with create_connection_pool() as pool:
    agent = load_agent(pool)
    load_chat(agent, pool)
    user_input = st.chat_input("Type a message...")
    query_anime_name = st.query_params.get('anime_name', None)
    if user_input:
        process_new_user_message(agent, user_input)
    if query_anime_name:
        llm_query = f'Pesquise sobre o anime {query_anime_name} e me diga onde posso assisti-lo.'
        process_new_user_message(agent, llm_query)
        st.query_params.clear()
