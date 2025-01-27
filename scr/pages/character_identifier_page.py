import base64

import streamlit as st
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.postgres import PostgresSaver

from scr.ai.llm_interaction import load_character_identifier_agent, process_new_user_message, load_messages, initialize_chat
from scr.infra.infra_postgres_db import create_connection_pool


st.markdown('### Adicione uma imagem para descobrir quem é o personagem!')
st.divider()
image = st.file_uploader('Upload Image', label_visibility="collapsed", type=['png', 'jpg', 'jpeg', 'gif'])


agent = load_character_identifier_agent()
config = {"configurable": {"user_id": "1", "thread_id": "2"}}
if image:
    st.divider()
    image_bytes = image.read()
    encoded_image = base64.b64encode(image_bytes).decode()
    chat = st.chat_message('human')
    chat.markdown("Quem é o personagem da imagem?")
    chat.image(image, width=600)
    initial_message = HumanMessage(content=[
        {"type": "text", "text": "Quem é o personagem que aparece na imagem?"},
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{encoded_image}"},},
    ])
    initialize_chat(agent, '1', '2', messages=initial_message)
