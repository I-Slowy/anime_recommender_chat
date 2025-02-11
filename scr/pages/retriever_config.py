import streamlit as st

from scr.infra.infra_vector_db import vectorstore_save_document
from scr.rag.process_data import load_site, text_split

url_site = st.text_input("Digite a URL do site")
if st.button("Carregar site", use_container_width=True):
    text = load_site(url_site)
    text_list = text_split(text, 1500, 200)
    vectorstore_save_document(text_list)
