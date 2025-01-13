import os
import streamlit as st
from dotenv import load_dotenv
from langgraph.checkpoint.memory import MemorySaver

from postgres_db import create_connection_pool
from rag.process_data import text_split
from rag.vector_db import vectorstore_save_document, search
from llm_interaction import load_model, initialize_chat, process_new_message


def page_chat(pool):
    # if st.button("embedding"):
    #     text_list = text_split()
    #     vectorstore_save_document(text_list)
    #     resultados = search('quais animes continuam nessa temporada?')
    #     st.chat_message('ai').write(resultados)
    agent = st.session_state.get('agent')
    initialize_chat(agent, pool)
    user_input = st.chat_input("Type a message...")
    if user_input:
        process_new_message(agent, user_input)
        st.rerun()


def main():
    with create_connection_pool() as pool:
        os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
        st.set_page_config(layout="wide")
        load_dotenv()
        load_model(pool)
        page_chat(pool)


if __name__ == "__main__":
    main()
