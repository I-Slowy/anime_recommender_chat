import streamlit as st

from scr.infra.infra_vector_db import user_vectorstore_count, vectorstore_save_document
from scr.rag.process_data import load_site, text_split
from scr.ui.auth import require_user

user = require_user()
user_id = user['id']

st.caption(
    f"Base de conhecimento de **@{user['username']}** — os documentos carregados aqui ficam visíveis "
    "somente para a sua conta."
)

doc_count = user_vectorstore_count(user_id)
if doc_count:
    st.info(f"Sua base vetorial possui {doc_count} trecho(s) indexado(s).")
else:
    st.info("Você ainda não carregou nenhum site. Sua base vetorial está vazia.")

url_site = st.text_input("Digite a URL do site", key="retriever_url")
if st.button("Carregar site", use_container_width=True, key="load_site_button"):
    url_site = (url_site or "").strip()
    if not url_site:
        st.warning("Digite a URL de um site para carregar.")
    else:
        try:
            with st.spinner("Carregando e indexando o site na sua base..."):
                text = load_site(url_site, user_id)
                text_list = text_split(text, 1500, 200)
                vectorstore_save_document(text_list, user_id)
            st.success(f"Site carregado! Sua base vetorial agora possui {user_vectorstore_count(user_id)} trecho(s).")
        except Exception as exc:
            st.error(f"Não foi possível carregar o site: {exc}")
