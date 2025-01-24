import base64

import streamlit as st

from scr.ai.llm_interaction import load_character_identifier_agent, initialize_character_identifier_chat

st.markdown('### Adicione uma imagem para descobrir quem é o personagem!')
st.divider()
agent = load_character_identifier_agent()
image = st.file_uploader('Upload Image', label_visibility="collapsed", type=['png', 'jpg', 'jpeg', 'gif'])

if image:
    image_bytes = image.read()
    encoded_image = base64.b64encode(image_bytes).decode()
    st.divider()
    chat = st.chat_message('human')
    chat.markdown("Quem é o personagem da imagem?")
    chat.image(image, width=500)
    initialize_character_identifier_chat(agent, encoded_image)
