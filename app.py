import os
import streamlit as st
from dotenv import load_dotenv

from scr.infra.infra_postgres_db import create_connection_pool
from scr.ai.llm_interaction import load_agent, load_chat, process_new_user_message
from scr.infra.infra_vector_db import vectorstore_save_document
from scr.rag.process_data import load_site, text_split


def page_chat(pool):
    if st.button("embedding"):
        text = load_site()
        text_list = text_split(text, 1500, 200)
        vectorstore_save_document(text_list)
    agent = load_agent(pool)
    load_chat(agent, pool)
    user_input = st.chat_input("Type a message...")
    if user_input:
        process_new_user_message(agent, user_input)
        st.rerun()


def main():
    load_dotenv()
    os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
    st.set_page_config(layout="wide")
    with create_connection_pool() as pool:
        page_chat(pool)


if __name__ == "__main__":
    main()
