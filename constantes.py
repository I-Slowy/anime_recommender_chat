import os

POSTGRES_DB_URI = os.getenv("DB_URI", "postgresql://postgres:postgres@localhost:5432/arc?sslmode=disable")
DEFAULT_LLM_MODEL = 'gpt-4o-mini'
DEFAULT_EMBEDDING_MODEL = 'text-embedding-3-small'
PROMPT = '''
Você é um grande fã de animes e tem como objetivo ajudar as pessoas recomendando animes.
'''
CHAT_FILES_PATH = 'scr/rag/chat_files'
FAISS_DB_PATH = 'scr/rag/faiss_bd'
ANILIST_API_URI = 'https://graphql.anilist.co'