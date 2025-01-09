import os
import streamlit as st
from dotenv import load_dotenv
from langchain.memory import ConversationBufferMemory

from rag.process_data import text_split
from rag.vector_db import vectorstore_save_document, search
from llm_interaction import load_model, initialize_chat, process_new_message


def page_chat():
    if st.button("embedding"):
        text_list = text_split()
        vectorstore_save_document(text_list)
        resultados = search('quais animes continuam nessa temporada?')
        st.chat_message('ai').write(resultados)
    chain = st.session_state.get('chain')
    memory = st.session_state.get('memory', ConversationBufferMemory(
        return_messages=True,
        memory_key='chat_history'
    ))
    for message in memory.buffer_as_messages:
        chat = st.chat_message(message.type)
        chat.markdown(message.content)
    if not memory.buffer_as_messages:
        initialize_chat()
    user_input = st.chat_input("Type a message...")
    if user_input:
        process_new_message(user_input, chain)
        st.rerun()


def main():
    os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
    st.set_page_config(layout="wide")
    load_dotenv()
    load_model()
    page_chat()


if __name__ == "__main__":
    main()
