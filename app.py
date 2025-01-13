import os
import streamlit as st
from dotenv import load_dotenv

from scr.infra.infra_postgres_db import create_connection_pool
from scr.ai.llm_interaction import load_agent, initialize_chat, process_new_message


def page_chat(pool):
    # if st.button("embedding"):
    #     text_list = text_split()
    #     vectorstore_save_document(text_list)
    #     resultados = search('quais animes continuam nessa temporada?')
    #     st.chat_message('ai').write(resultados)
    agent = load_agent(pool)
    initialize_chat(agent, pool)
    user_input = st.chat_input("Type a message...")
    if user_input:
        process_new_message(agent, user_input)
        st.rerun()


def main():
    load_dotenv()
    os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
    st.set_page_config(layout="wide")
    with create_connection_pool() as pool:
        page_chat(pool)


if __name__ == "__main__":
    main()
