from datetime import datetime
from enum import Enum
from typing import Optional

from langchain_core.tools import tool
from pydantic.v1 import BaseModel, Field

from scr.infra.infra_vector_db import mmr_search
from scr.rag.web_crawler import research_latest_season_guide
from scr.infra.anilist_web_client import anilist_anime_search, get_anime_by_media_id, get_season_animes, \
    anilist_character_search, get_anime_staff_by_media_id, get_anime_studios_by_media_id, \
    get_anime_recommendation_by_media_id, get_anime_reviews_by_media_id


class MmrRetrieverArgs(BaseModel):
    query: str = Field(
        description=(
            'A string que contém a consulta para busca, utilizada para encontrar documentos '
            'semelhantes na base de dados vetorial. A consulta deve ser expressa de forma clara, '
            'contendo no mínimo cinco (5) termos semelhantes, otimizados de forma inteligente com base '
            'na mensagem do usuário e alinhados ao objetivo da consulta, visando maximizar informações relevantes.'
        )
    )
    k: Optional[int] = Field(description='Número de documentos que serão retornados. Recomendado >= 5.', default=5)
    fetch_k: Optional[int] = Field(
        description='Número de documentos a serem recuperados do banco de dados de vetores. Recomendado >= 20.',
        default=20
    )


def create_mmr_retriever_tool(user_id: str):
    """Cria a tool de recuperação vinculada à base vetorial de um único usuário."""

    @tool(args_schema=MmrRetrieverArgs)
    def mmr_retriever(query: str, k: Optional[int] = 5, fetch_k: Optional[int] = 20) -> str:
        """Recupera documentos relevantes utilizando Max-Marginal-Relevance a partir de uma query fornecida. Retorna os
        documentos mais relevantes e seus metadados como uma string formatada."""
        return mmr_search(query, k, fetch_k, user_id=user_id)

    return mmr_retriever


@tool()
def anime_searcher(anime_title: str) -> dict:
    """Utiliza a API do AniList para buscar dados relevantes de um anime a partir de seu título. Retorna informações
    detalhadas como sinopse, data de lançamento, gêneros, trailer, links de streaming, número de episódios, imagem de capa,
    status de lançamento, score, formato de lançamento, links oficiais, animes relacionados, id e URL do AniList.
    Se o anime retornado não é exatamente o que você queria buscar, mas ele está no campo 'relations', use o ID para
    buscar o anime usando a tool anime_by_id. Se não estiver no campo 'relations', tente ser mais específico no título
    e realizar a busca novamente."""
    anime_data = anilist_anime_search(anime_title)
    return anime_data


@tool()
def character_searcher(character_name: str) -> dict:
    """Utiliza a API do AniList para buscar dados relevantes de um personagem a partir de seu nome. Retorna informações
    detalhadas como nome completo, nomes alternativos, gênero, idade, data de nascimento/aniversário, tipo sanguíneo,
    descrição, imagem do personagem, animes e mangás em que aparece, id e URL do AniList."""
    character_data = anilist_character_search(character_name)
    return character_data


@tool()
def get_anime_by_id(anime_id: int) -> dict:
    """Utiliza a API do AniList para buscar dados relevantes de um anime a partir de seu ID. Retorna informações
    detalhadas como sinopse, data de lançamento, gêneros, trailer, links de streaming, número de episódios, imagem de capa,
    status de lançamento, score, formato de lançamento, links oficiais, animes relacionados, id e URL do AniList."""
    anime_data = get_anime_by_media_id(anime_id)
    return anime_data


class Season(Enum):
    WINTER = "WINTER"
    SPRING = "SPRING"
    SUMMER = "SUMMER"
    FALL = "FALL"


@tool()
def get_animes_by_season(year: int, season: Season) -> dict:
    """Utiliza a API do AniList para buscar os animes de uma temporada e ano específico. Retorna uma lista de animes
    com informações básicas como id, título, data de lançamento, gêneros, imagem de capa e status de lançamento.
    Caso apareçam muitos animes, exiba os mais famosos e esperados da temporada ao usuário."""
    season_animes = get_season_animes(year, season.value)
    return season_animes


@tool()
def get_anime_staff(anime_id: int) -> dict:
    """Utiliza a API do AniList para buscar os membros da equipe de um anime a partir de seu ID. Retorna uma lista de
    membros da equipe com informações como nome, imagem e função."""
    staff_data = get_anime_staff_by_media_id(anime_id)
    return staff_data


@tool()
def get_anime_studios(anime_id: int) -> dict:
    """Utiliza a API do AniList para buscar os estúdios que participaram da produção de um anime a partir de seu ID.
    Retorna uma lista de estúdios com informações como nome, id, e outros animes que participou."""
    studios_data = get_anime_studios_by_media_id(anime_id)
    return studios_data


@tool()
def get_anime_recommendations(anime_id: int) -> dict:
    """Utiliza a API do AniList para buscar recomendações de um anime específico. Retorna uma lista de
    recomendações com informações básicas como id, título, gêneros e imagem de capa.
    Caso haja muitos animes, exiba primeiramente as recomendações mais relevantes, e caso o usuário já as tenha
    assistido, ou demonstrar uma reação negativa, pergunte ao usuário de quais gêneros e elementos ele mais gostou do
    anime do qual pediu recomendações, e com base nisso exiba recomendações mais precisas, assertivas e customizadas
    para o usuário.
    Se o usuário se mostrar interessado em um anime específico, utilize o ID para buscar mais informações sobre ele."""
    recommendations_data = get_anime_recommendation_by_media_id(anime_id)
    return recommendations_data


@tool()
def get_anime_reviews(anime_id: int) -> dict:
    """Utiliza a API do AniList para buscar resumos de reviews de um anime específico. Retorna uma lista de resumos
    acompanhados de informações como id, rating e score."""
    reviews_data = get_anime_reviews_by_media_id(anime_id)
    return reviews_data


@tool()
def get_current_date() -> str:
    """Retorna a data atual no formato YYYY-MM-DD."""
    current_date = datetime.now().strftime("%Y-%m-%d")
    return f'A data de hoje é: {current_date}'


def create_season_guide_researcher_tool(user_id: str):
    """Cria a tool que pesquisa e indexa o guia de temporada mais recente para o usuário."""

    @tool()
    def season_guide_researcher() -> str:
        """Pesquisa automaticamente no site IntoxiAnime o guia de temporada mais recente. Acessa a categoria
        'Guia da Temporada', identifica o post mais recente, baixa o conteúdo e indexa os trechos na base vetorial
        do usuário. Use quando o usuário perguntar sobre os animes da temporada atual ou pedir o guia mais recente.
        Depois de usar esta ferramenta, use a ferramenta mmr_retriever para consultar animes, sinopses, gêneros,
        streaming, datas de estreia e comentários do guia."""
        try:
            result = research_latest_season_guide(user_id)
        except Exception as exc:
            return f"Não foi possível pesquisar o guia de temporada mais recente: {exc}"

        guide = result.guide
        published_at = (
            guide.published_at.strftime("%d/%m/%Y %H:%M UTC")
            if guide.published_at
            else "data desconhecida"
        )
        return (
            f"Guia de temporada mais recente encontrado e indexado: {guide.title}\n"
            f"URL: {guide.url}\n"
            f"Publicado em: {published_at}\n"
            f"Trechos indexados: {result.chunks_indexed} (total na base: {result.total_chunks}).\n"
            "Use a ferramenta mmr_retriever para consultar os detalhes do guia."
        )

    return season_guide_researcher


def get_tools(user_id: str) -> list:
    """Retorna as tools do agente, com o retriever isolado para o usuário informado."""
    return [
        get_current_date,
        anime_searcher,
        character_searcher,
        get_animes_by_season,
        get_anime_by_id,
        get_anime_recommendations,
        get_anime_reviews,
        get_anime_staff,
        get_anime_studios,
        create_mmr_retriever_tool(user_id),
        create_season_guide_researcher_tool(user_id),
    ]
