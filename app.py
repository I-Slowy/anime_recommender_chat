import os
import streamlit as st
from dotenv import load_dotenv


def main():
    load_dotenv()
    st.set_page_config(
        page_title="Recommender Chat",
        page_icon="😉",
        layout="wide"
    )
    os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'

    pages = {
        "Páginas:": [
            st.Page("scr/pages/chat_page.py", icon='💬', title="Recommender Chat", default=True),
            st.Page("scr/pages/character_identifier_page.py", icon='🕵️‍♂️', title="Quem é o personagem?"),
            st.Page("scr/pages/calendar_page.py", icon='📆', title="Season Calendar"),
            st.Page("scr/pages/retriever_page.py", icon='📄', title="Retriever Config"),
        ]
    }

    pg = st.navigation(pages)
    pg.run()


if __name__ == "__main__":
    main()
