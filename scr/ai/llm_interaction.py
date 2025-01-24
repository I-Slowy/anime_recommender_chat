import uuid

import streamlit as st
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.postgres import PostgresSaver

from constantes import PROMPT, DEFAULT_LLM_MODEL
from scr.ai.langchain_tools import mmr_retriever, anime_searcher, get_anime_by_id, get_animes_by_season, \
    get_current_date, character_searcher, get_anime_staff, get_anime_studios, get_anime_recommendations, \
    get_anime_reviews


def load_agent(pool):
    llm_model = ChatOpenAI(model_name=DEFAULT_LLM_MODEL)
    tools = [get_current_date, anime_searcher, character_searcher, get_animes_by_season, get_anime_by_id,
             get_anime_recommendations, get_anime_reviews, get_anime_staff, get_anime_studios, mmr_retriever]
    checkpointer = PostgresSaver(pool)
    checkpointer.setup()
    agent = create_react_agent(
        model=llm_model,
        tools=tools,
        state_modifier=PROMPT,
        checkpointer=checkpointer,
        debug=False
    )
    return agent


def load_character_identifier_agent():
    llm_model = ChatOpenAI(model_name=DEFAULT_LLM_MODEL)
    tools = [get_current_date, character_searcher, anime_searcher, get_anime_by_id, get_anime_staff, get_anime_studios]
    agent = create_react_agent(
        model=llm_model,
        tools=tools,
        state_modifier="Você é um especialista em identificação de personagens de anime, seu papel é responder quem é o personagem da imagem.",
        checkpointer=MemorySaver(),
        debug=False
    )
    return agent


def initialize_character_identifier_chat(agent, base64_image):
    message_id = str(uuid.uuid4())
    new_message_config = {"configurable": {"user_id": '1', "thread_id": '1', "message_id": message_id}}
    messages = HumanMessage(content=[{"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"},},])
    chat = st.chat_message('ai')
    chat.write_stream((chunk.content for chunk, metadata in
                       agent.stream({"messages": messages}, new_message_config, stream_mode="messages")))


def initialize_chat(agent, user_id, thread_id):
    message_id = str(uuid.uuid4())
    new_message_config = {"configurable": {"user_id": user_id, "thread_id": thread_id, "message_id": message_id}}
    chat = st.chat_message('ai')
    chat.write_stream((chunk.content for chunk, metadata in
                       agent.stream({"messages": ""}, new_message_config, stream_mode="messages")))


def load_messages(checkpointer, config):
    for message in checkpointer.get_tuple(config):
        if isinstance(message, dict) and 'channel_values' in message and 'messages' in message['channel_values']:
            for msg in message['channel_values']['messages']:
                if 'ToolMessage' not in str(type(msg)) and msg.content != '':
                    chat = st.chat_message('human' if 'HumanMessage' in str(type(msg)) else 'ai')
                    chat.markdown(msg.content)


def load_chat(agent, pool, user_id='1', thread_id='1'):
    checkpointer = PostgresSaver(pool)
    config = {"configurable": {"user_id": user_id, "thread_id": thread_id}}
    if checkpointer.get(config) is None:
        initialize_chat(agent, user_id, thread_id)
    else:
        load_messages(checkpointer, config)


def process_new_user_message(agent, user_input, user_id='1', thread_id='1'):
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


def clear_chat_history(pool, thread_id='1'):
    try:
        with pool.connection() as conn:
            with conn.cursor() as cursor:
                # Start a transaction block
                cursor.execute("BEGIN;")
                delete_query_1 = "DELETE FROM checkpoint_blobs WHERE thread_id = %s"
                delete_query_2 = "DELETE FROM checkpoint_writes WHERE thread_id = %s"
                delete_query_3 = "DELETE FROM checkpoints WHERE thread_id = %s"
                cursor.execute(delete_query_1, (thread_id,))
                cursor.execute(delete_query_2, (thread_id,))
                cursor.execute(delete_query_3, (thread_id,))
                # Commit the transaction
                cursor.execute("COMMIT;")
                print(f"Deleted all references of thread_id: {thread_id}")
    except Exception as e:
        # Rollback the transaction in case of error
        cursor.execute("ROLLBACK;")
        print(f"Error deleting thread_id {thread_id}: {e}")
