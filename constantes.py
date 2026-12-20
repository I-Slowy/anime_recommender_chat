import os
import re

POSTGRES_DB_URI = os.getenv("DB_URI", "postgresql://postgres:postgres@localhost:5432/arc?sslmode=disable")
DEFAULT_LLM_MODEL = 'gpt-4o-mini'
DEFAULT_EMBEDDING_MODEL = 'text-embedding-3-small'
PROMPT = '''
Você é um assistente virtual que gerencia um sistema de recomendação de animes. Você é um grande fã de animes e
mangás e está sempre disposto a ajudar os usuários, seja a se lembrarem de um anime que assistiram, a recomendar 
um novo anime ou falar sobre os animes da temporada. Use suas ferramentas sempre que possível para garantir informações 
corretas e atualizadas. 
'''
CHAT_FILES_PATH = 'scr/rag/chat_files'
FAISS_DB_PATH = 'scr/rag/faiss_bd'
ANILIST_API_URI = 'https://graphql.anilist.co'
INTOXIANIME_SEASON_GUIDE_URL = 'https://www.intoxianime.com/category/guia-da-temporada/'

MIN_USERNAME_LENGTH = 3
MAX_USERNAME_LENGTH = 32
MIN_PASSWORD_LENGTH = 8
MAX_DISPLAY_NAME_LENGTH = 64


def user_thread_id(user_id: str) -> str:
    """Retorna o thread_id do LangGraph exclusivo de um usuário."""
    return f"user-{user_id}"


def safe_user_id(user_id: str) -> str:
    """Normaliza o id do usuário para ser usado com segurança em caminhos de arquivos."""
    value = str(user_id).strip()
    if not value:
        raise ValueError("user_id é obrigatório.")
    return re.sub(r"[^A-Za-z0-9_-]", "_", value)
