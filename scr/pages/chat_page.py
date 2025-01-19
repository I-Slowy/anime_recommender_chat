import streamlit as st

from scr.infra.infra_postgres_db import create_connection_pool
from scr.ai.llm_interaction import load_agent, load_chat, process_new_user_message


with create_connection_pool() as pool:
    agent = load_agent(pool)
    load_chat(agent, pool)
    user_input = st.chat_input("Type a message...")
    if user_input:
        process_new_user_message(agent, user_input)
