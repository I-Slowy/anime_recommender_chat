import os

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