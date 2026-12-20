import streamlit as st

from scr.infra.app_resources import get_pool
from scr.infra.infra_user_db import (
    AuthError,
    authenticate_user,
    create_user,
)
from scr.ui.auth import login_user


def _handle_login(pool, db_error, username, password):
    if db_error is not None:
        st.error("Não foi possível conectar ao banco de dados. Tente novamente em instantes.")
        return
    if not (username or "").strip() or not password:
        st.warning("Informe usuário e senha.")
        return
    try:
        with st.spinner("Entrando..."):
            user = authenticate_user(pool, username, password)
    except Exception as exc:
        st.error(f"Não foi possível autenticar agora. Tente novamente. ({type(exc).__name__})")
        return
    if user is None:
        st.error("Usuário ou senha inválidos.")
        return
    login_user(user)
    st.session_state["flash"] = f"Bem-vindo(a) de volta, {user['display_name']}!"
    st.rerun()


def _handle_register(pool, db_error, username, display_name, password, password_confirm):
    if db_error is not None:
        st.error("Não foi possível conectar ao banco de dados. Tente novamente em instantes.")
        return
    if password != password_confirm:
        st.error("As senhas não conferem.")
        return
    try:
        with st.spinner("Criando sua conta..."):
            user = create_user(pool, username, password, display_name)
    except AuthError as exc:
        st.error(str(exc))
        return
    except Exception as exc:
        st.error(f"Não foi possível criar a conta agora. Tente novamente. ({type(exc).__name__})")
        return
    login_user(user)
    st.session_state["flash"] = f"Conta criada com sucesso! Bem-vindo(a), {user['display_name']}!"
    st.rerun()


def render_landing_page():
    """Página pública (landing) com formulários de login e criação de conta."""
    st.title("🍥 Anime Recommender Chat")
    st.markdown(
        "Converse com um especialista em animes: descubra o que assistir, acompanhe os lançamentos "
        "da temporada e monte sua própria base de conhecimento — tudo salvo na sua conta."
    )
    st.divider()

    pool = None
    db_error = None
    try:
        pool = get_pool()
    except Exception as exc:  # banco indisponível: a landing continua abrindo com aviso
        db_error = exc

    features_col, auth_col = st.columns([1.15, 1], gap="large")

    with features_col:
        st.subheader("O que você pode fazer")
        st.markdown(
            "- **💬 Chat com memória** — recomendações personalizadas com dados do AniList e um "
            "histórico de conversa exclusivo da sua conta.\n"
            "- **📆 Calendário da temporada** — acompanhe os próximos episódios dos animes que estão "
            "em exibição e peça detalhes com um clique.\n"
            "- **📄 Sua base de conhecimento** — carregue sites de guias e notícias na sua base "
            "vetorial para respostas com contexto.\n"
            "- **🔒 Isolamento entre usuários** — cada conta tem seu próprio histórico, arquivos e "
            "índice de busca. Nada vaza de um usuário para outro."
        )
        st.subheader("Como funciona")
        st.markdown(
            "1. Crie sua conta com um nome de usuário e uma senha com pelo menos 8 caracteres.\n"
            "2. Converse com o assistente e peça recomendações, pesquisas sobre animes, "
            "personagens e estúdios.\n"
            "3. Personalize seu contexto carregando sites na sua base de conhecimento e limpe "
            "seu chat quando quiser."
        )

    with auth_col:
        with st.container(border=True):
            st.subheader("Acesse sua conta")
            st.caption("Entre para continuar ou crie uma conta gratuita.")
            if db_error is not None:
                st.warning(
                    "Banco de dados indisponível. Verifique se o PostgreSQL está rodando "
                    "(ex.: `docker compose up -d`) e recarregue a página."
                )
                with st.expander("Detalhes técnicos"):
                    st.code(f"{type(db_error).__name__}: {db_error}")

            login_tab, register_tab = st.tabs(["🔑 Entrar", "✨ Criar conta"])

            with login_tab:
                with st.form("login_form", clear_on_submit=False):
                    login_username = st.text_input("Usuário", key="login_username", placeholder="seu_usuario")
                    login_password = st.text_input(
                        "Senha", type="password", key="login_password", placeholder="Sua senha"
                    )
                    login_submitted = st.form_submit_button("Entrar", type="primary", use_container_width=True)
                if login_submitted:
                    _handle_login(pool, db_error, login_username, login_password)

            with register_tab:
                with st.form("register_form", clear_on_submit=False):
                    register_username = st.text_input(
                        "Usuário", key="register_username", placeholder="letras, números, . _ - (3 a 32)"
                    )
                    register_display_name = st.text_input(
                        "Nome de exibição (opcional)", key="register_display_name", placeholder="Como quer ser chamado"
                    )
                    register_password = st.text_input(
                        "Senha", type="password", key="register_password",
                        placeholder="Pelo menos 8 caracteres"
                    )
                    register_password_confirm = st.text_input(
                        "Confirmar senha", type="password", key="register_password_confirm",
                        placeholder="Repita a senha"
                    )
                    register_submitted = st.form_submit_button(
                        "Criar conta", type="primary", use_container_width=True
                    )
                if register_submitted:
                    _handle_register(
                        pool, db_error, register_username, register_display_name,
                        register_password, register_password_confirm
                    )
