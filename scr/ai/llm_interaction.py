import uuid

import streamlit as st
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.postgres import PostgresSaver

from scr.ai.langchain_tools import retrieve

PROMPT = '''
Você é um grande fã de animes e tem como objetivo ajudar as pessoas recomendando animes.
'''


def load_agent(pool):
    model = ChatOpenAI(model_name='gpt-4o-mini')
    tools = [retrieve]
    checkpointer = PostgresSaver(pool)
    checkpointer.setup()
    agent = create_react_agent(
        model,
        tools=tools,
        state_modifier=PROMPT,
        checkpointer=checkpointer
    )
    return agent


def initialize_chat(agent, pool, user_id='1', thread_id='1'):
    checkpointer = PostgresSaver(pool)
    config = {"configurable": {"user_id": user_id, "thread_id": thread_id}}
    if checkpointer.get(config) is None:
        message_id = str(uuid.uuid4())
        new_message_config = {"configurable": {"user_id": user_id, "thread_id": thread_id, "message_id": message_id}}
        chat = st.chat_message('ai')
        chat.write_stream((chunk.content for chunk, metadata in agent.stream({"messages": ""}, new_message_config, stream_mode="messages")))
    else:
        for message in checkpointer.get_tuple(config):
            if isinstance(message, dict) and 'channel_values' in message and 'messages' in message['channel_values']:
                for msg in message['channel_values']['messages']:
                    if 'ToolMessage' not in str(type(msg)) and msg.content != '':
                        chat = st.chat_message('human' if 'HumanMessage' in str(type(msg)) else 'ai')
                        chat.markdown(msg.content)


def process_new_message(agent, user_input, user_id='1', thread_id='1'):
    chat = st.chat_message('human')
    chat.markdown(user_input)
    chat = st.chat_message('ai')
    message_id = str(uuid.uuid4())
    config = {"configurable": {"user_id": user_id, "thread_id": thread_id, "message_id": message_id}}
    chat.write_stream(
        (
            chunk.content
            for chunk, metadata in agent.stream({"messages": [user_input]}, config, stream_mode="messages")
            if 'ToolMessage' not in str(type(chunk)) and chunk.content != ''
        )
    )
