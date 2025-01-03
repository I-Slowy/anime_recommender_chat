from dotenv import load_dotenv
import streamlit as st
from langchain.memory import ConversationBufferMemory

from llm_interaction import load_model, initialize_chat, process_new_message

st.set_page_config(layout="wide")

def page_chat():
    chain = st.session_state.get('chain')
    memory = st.session_state.get("memory", ConversationBufferMemory())
    for message in memory.buffer_as_messages:
        chat = st.chat_message(message.type)
        chat.markdown(message.content)
    if not memory.buffer_as_messages:
        initialize_chat(chain, memory)
    user_input = st.chat_input("Type a message...")
    if user_input:
        process_new_message(user_input, chain, memory)
        st.rerun()

def main():
    load_dotenv()
    load_model()
    page_chat()

if __name__ == "__main__":
    main()
