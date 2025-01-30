import streamlit as st

from scr.infra.infra_vector_db import vectorstore_save_document
from scr.rag.process_data import load_site, text_split

url = st.text_input('URL')

chunk_size = st.number_input('Chunk Size',
                             min_value=1000,
                             max_value=10000,
                             step=1,
                             format="%d")

chunk_overlap = st.number_input('Chunk Overlap',
                                min_value=100,
                                max_value=2500,
                                step=1,
                                format="%d")

split_text = st.toggle('Text Split')


if st.button("Embedding"):
    text = load_site(url)
    if split_text:
        text = text_split(text, chunk_size, chunk_overlap)
    vectorstore_save_document(text)

