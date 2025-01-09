import streamlit as st
from langchain.agents import AgentExecutor
from langchain.agents.format_scratchpad import format_to_openai_function_messages
from langchain.agents.output_parsers import OpenAIFunctionsAgentOutputParser
from langchain.memory import ConversationBufferMemory
from langchain_core.runnables import RunnablePassthrough
from langchain_core.utils.function_calling import convert_to_openai_function
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from rag.langchain_tools import retrieve

PROMPT = '''
Você é um grande fã de animes e tem como objetivo ajudar as pessoas recomendando animes
'''


def load_model():
    template = ChatPromptTemplate.from_messages([
        ('system', PROMPT),
        MessagesPlaceholder(variable_name='chat_history'),
        ('user', '{input}'),
        MessagesPlaceholder(variable_name='agent_scratchpad')
    ])
    chat_model = ChatOpenAI(model_name='gpt-4o-mini')

    tools = [retrieve]
    tools_json = [convert_to_openai_function(tool) for tool in tools]
    pass_through = RunnablePassthrough.assign(
        agent_scratchpad=lambda x: format_to_openai_function_messages(x['intermediate_steps'])
    )
    agent_chain = pass_through | template | chat_model.bind(functions=tools_json) | OpenAIFunctionsAgentOutputParser()

    memory = st.session_state.get('memory')
    agent_executor = AgentExecutor(
        agent=agent_chain,
        tools=tools,
        memory=memory,
    )
    st.session_state['chain'] = agent_executor


def initialize_chat():
    prompt = ChatPromptTemplate.from_messages([('system', PROMPT)])
    chat_model = ChatOpenAI(model_name='gpt-4o-mini')
    memory = ConversationBufferMemory(return_messages=True, memory_key='chat_history')
    chain = prompt | chat_model
    chat = st.chat_message('ai')
    response = chat.write_stream(chain.stream({}))
    memory.chat_memory.add_ai_message(response)
    st.session_state['memory'] = memory


def process_new_message(user_input, chain):
    chat = st.chat_message('human')
    chat.markdown(user_input)
    chat = st.chat_message('ai')
    chat.write_stream(chain.stream({'input': user_input}))
    # for chunk in chain.stream({'input': user_input}):
        # chat.write(print(chunk['output']))
