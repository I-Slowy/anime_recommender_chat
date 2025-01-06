import streamlit as st
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

PROMPT = '''
Você é um grande fã de animes e tem como objetivo ajudar as pessoas recomendando animes
'''
def load_model():
    template = ChatPromptTemplate.from_messages([
        ('system', PROMPT),
        ('placeholder', '{chat_history}'),
        ('user', '{user_input}')
    ])
    chat_model = ChatOpenAI(model='gpt-4o-mini')
    chain = template | chat_model
    st.session_state['chain'] = chain

def initialize_chat(chain, memory):
    chat = st.chat_message('ai')
    response = chat.write_stream(chain.stream({'user_input': '', 'chat_history': []}))
    memory.chat_memory.add_ai_message(response)
    st.session_state['memory'] = memory

def process_new_message(user_input, chain,  memory):
    chat = st.chat_message('human')
    chat.markdown(user_input)
    chat = st.chat_message('ai')
    response = chat.write_stream(chain.stream({'user_input': user_input, 'chat_history': memory.buffer_as_messages}))
    memory.chat_memory.add_user_message(user_input)
    memory.chat_memory.add_ai_message(response)
    st.session_state['memory'] = memory