import os

from dotenv import load_dotenv

# Carrega o .env antes de importar módulos que leem variáveis de ambiente (ex.: constantes.py).
load_dotenv()
os.environ.setdefault('KMP_DUPLICATE_LIB_OK', 'True')

import streamlit as st  # noqa: E402

from scr.ui.auth import current_user, logout_user  # noqa: E402
from scr.ui.landing_page import render_landing_page  # noqa: E402

def _render_user_sidebar(user):
    with st.sidebar:
        st.markdown("### 🍥 Anime Recommender")
        st.divider()
        st.caption("Páginas:")
        st.page_link("scr/pages/chat_page.py", icon="💬", label="Recommender Chat")
        st.page_link("scr/pages/calendar_page.py", icon="📆", label="Season Calendar")
        st.page_link("scr/pages/retriever_config.py", icon="📄", label="Retriever Config")
        st.divider()
        st.markdown(f"**👤 {user['display_name']}**")
        st.caption(f"@{user['username']}")
        if st.button("Sair da conta", icon="🚪", use_container_width=True, key="logout_button"):
            logout_user()
            st.rerun()
        st.divider()


def main():
    st.set_page_config(
        page_title="Recommender Chat",
        page_icon="😉",
        layout="wide"
    )

    user = current_user()
    if user is None:
        landing = st.navigation(
            [st.Page(render_landing_page, title="Entrar", icon="🔐", default=True)],
            position="hidden",
        )
        landing.run()
        return

    flash_message = st.session_state.pop("flash", None)
    if flash_message:
        st.toast(flash_message, icon="👋")

    pages = {
        "Páginas:": [
            st.Page("scr/pages/chat_page.py", icon='💬', title="Recommender Chat", default=True),
            st.Page("scr/pages/calendar_page.py", icon='📆', title="Season Calendar"),
            st.Page("scr/pages/retriever_config.py", icon='📄', title="Retriever Config"),
        ]
    }

    pg = st.navigation(pages, position="hidden")
    _render_user_sidebar(user)
    pg.run()


if __name__ == "__main__":
    main()
