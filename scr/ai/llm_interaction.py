import uuid

import streamlit as st
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.postgres import PostgresSaver

from constantes import PROMPT, DEFAULT_LLM_MODEL
from scr.ai.langchain_tools import get_tools


def load_agent(pool, user_id):
    """Cria o agente do LangGraph com as tools isoladas para o usuário informado.

    O pool deve ter sido inicializado previamente com `init_database(pool)`.
    """
    llm_model = ChatOpenAI(model_name=DEFAULT_LLM_MODEL)
    tools = get_tools(user_id)
    checkpointer = PostgresSaver(pool)
    agent = create_react_agent(
        model=llm_model,
        tools=tools,
        state_modifier=PROMPT,
        checkpointer=checkpointer,
        debug=False
    )
    return agent


def _message_text(content):
    """Extrai o texto de mensagens cujo conteúdo pode ser string ou lista de blocos."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict):
                parts.append(block.get("text", ""))
            elif isinstance(block, str):
                parts.append(block)
        return "\n".join(part for part in parts if part)
    return ""


def initialize_chat(agent, user_id, thread_id):
    message_id = str(uuid.uuid4())
    new_message_config = {"configurable": {"user_id": user_id, "thread_id": thread_id, "message_id": message_id}}
    chat = st.chat_message('ai')
    chat.write_stream((chunk.content for chunk, metadata in
                       agent.stream({"messages": ""}, new_message_config, stream_mode="messages")))


def load_messages(checkpointer, config):
    checkpoint = checkpointer.get(config)
    if not checkpoint:
        return
    for msg in checkpoint.get('channel_values', {}).get('messages', []):
        msg_type = type(msg).__name__
        if msg_type == 'ToolMessage':
            continue
        content = _message_text(getattr(msg, 'content', ''))
        if not content:
            continue
        chat = st.chat_message('human' if msg_type == 'HumanMessage' else 'ai')
        chat.markdown(content)


def load_chat(agent, pool, user_id, thread_id):
    checkpointer = PostgresSaver(pool)
    config = {"configurable": {"user_id": user_id, "thread_id": thread_id}}
    if checkpointer.get(config) is None:
        initialize_chat(agent, user_id, thread_id)
    else:
        load_messages(checkpointer, config)


def process_new_user_message(agent, user_input, user_id, thread_id):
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


def clear_chat_history(pool, thread_id):
    """Remove apenas o histórico do thread informado (de um único usuário)."""
    checkpointer = PostgresSaver(pool)
    checkpointer.delete_thread(thread_id)
