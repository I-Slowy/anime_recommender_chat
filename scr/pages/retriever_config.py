import streamlit as st

from scr.infra.infra_vector_db import vectorstore_save_document
from scr.rag.process_data import load_site, text_split

if st.button("embedding"):
    text = load_site()
    text_list = text_split(text, 1500, 200)
    vectorstore_save_document(text_list)
