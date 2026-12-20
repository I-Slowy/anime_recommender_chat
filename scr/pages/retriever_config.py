import streamlit as st

from constantes import INTOXIANIME_SEASON_GUIDE_URL
from scr.infra.infra_vector_db import vectorstore_save_document
from scr.rag.process_data import load_site, text_split
from scr.rag.web_crawler import SeasonGuideCrawlError, research_latest_season_guide

st.subheader("🍥 Guia da temporada mais recente")
st.caption(
    "O crawler acessa automaticamente a categoria **Guia da Temporada** do IntoxiAnime "
    f"({INTOXIANIME_SEASON_GUIDE_URL}), descobre qual é o guia mais recente e indexa o "
    "conteúdo na base vetorial — sem precisar informar a URL."
)

if st.button(
    "Pesquisar e indexar guia mais recente",
    icon="🔎",
    use_container_width=True,
    key="research_latest_guide_button",
):
    try:
        with st.spinner("Pesquisando o guia mais recente no IntoxiAnime e indexando o conteúdo..."):
            result = research_latest_season_guide()
    except SeasonGuideCrawlError as exc:
        st.session_state.pop("latest_guide_result", None)
        st.error(f"Não foi possível pesquisar o guia mais recente: {exc}")
    except Exception as exc:
        st.session_state.pop("latest_guide_result", None)
        st.error(f"Não foi possível carregar o guia mais recente: {exc}")
    else:
        guide = result.guide
        st.session_state["latest_guide_result"] = {
            "title": guide.title,
            "url": guide.url,
            "published_at": (
                guide.published_at.strftime("%d/%m/%Y %H:%M UTC") if guide.published_at else None
            ),
            "chunks_indexed": result.chunks_indexed,
        }
        st.rerun()

latest_result = st.session_state.get("latest_guide_result")
if latest_result:
    st.success(f"Guia mais recente indexado: **{latest_result['title']}**")
    st.markdown(f"🔗 Fonte: {latest_result['url']}")
    if latest_result.get("published_at"):
        st.markdown(f"🗓️ Publicado em: {latest_result['published_at']}")
    st.info(f"Foram indexados {latest_result['chunks_indexed']} trecho(s) do guia na base vetorial.")

st.divider()
st.subheader("Carregar site manualmente")
st.caption("Se preferir, informe a URL de qualquer página para carregar e indexar manualmente.")

url_site = st.text_input("Digite a URL do site")
if st.button("Carregar site", use_container_width=True):
    url_site = (url_site or "").strip()
    if not url_site:
        st.warning("Digite a URL de um site para carregar.")
    else:
        try:
            with st.spinner("Carregando e indexando o site na base..."):
                text = load_site(url_site)
                text_list = text_split(text, 1500, 200)
                vectorstore_save_document(text_list)
            st.success("Site carregado e indexado com sucesso!")
        except Exception as exc:
            st.error(f"Não foi possível carregar o site: {exc}")
