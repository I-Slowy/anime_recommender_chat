import streamlit as st

_SESSION_KEY = "auth_user"


def current_user():
    """Retorna o usuário autenticado na sessão atual ou None."""
    user = st.session_state.get(_SESSION_KEY)
    if not isinstance(user, dict) or "id" not in user:
        return None
    return user


def login_user(user: dict):
    """Guarda os dados públicos do usuário na sessão do Streamlit."""
    st.session_state[_SESSION_KEY] = {
        "id": str(user["id"]),
        "username": user["username"],
        "display_name": user.get("display_name") or user["username"],
    }


def logout_user():
    """Encerra a sessão e limpa qualquer estado local do usuário."""
    st.session_state.clear()


def require_user():
    """Garante que a página só seja executada com um usuário autenticado."""
    user = current_user()
    if user is None:
        st.warning("Faça login para acessar esta página.")
        st.stop()
    return user
