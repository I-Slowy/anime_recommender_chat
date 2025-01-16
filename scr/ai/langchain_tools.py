from typing import Optional

import requests
from langchain_community.vectorstores import FAISS
from langchain_core.tools import tool
from langchain_openai import OpenAIEmbeddings
from pydantic.v1 import BaseModel, Field

from constantes import DEFAULT_EMBEDDING_MODEL, FAISS_DB_PATH, ANILIST_API_URI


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


@tool(args_schema=MmrRetrieverArgs)
def mmr_retriever(query: str, k: Optional[int] = 5, fetch_k: Optional[int] = 20) -> str:
    """Recupera documentos relevantes utilizando Max-Marginal-Relevance a partir de uma query fornecida. Retorna os
    documentos mais relevantes e seus metadados como uma string formatada."""
    vectorstore = FAISS.load_local(
        FAISS_DB_PATH,
        OpenAIEmbeddings(model=DEFAULT_EMBEDDING_MODEL),
        allow_dangerous_deserialization=True
    )
    retrieved_docs = vectorstore.max_marginal_relevance_search(query=query, k=k, fetch_k=fetch_k)
    serialized_response = "\n\n".join(
        f"Source: {doc.metadata}\n" f"Content: {doc.page_content}"
        for doc in retrieved_docs
    )
    return serialized_response


@tool()
def anime_searcher(anime_title: str) -> dict:
    """Utiliza a API do AniList para buscar dados relevantes de um anime a partir de seu título. Retorna informações
    úteis como sinopse, data de lançamento, gêneros, trailer, links de streaming, número de episódios, imagem de capa,
    status de lançamento, score, formato de lançamento, links oficiais, animes relacionados, e URL do AniList.
    Se o anime retornado não é exatamente o que você queria buscar, mas ele está no campo 'relations', use o ID para
    buscar o anime usando a tool anime_by_id. Se não estiver no campo 'relations', tente ser mais específico no título
    e realizar a busca novamente."""
    query = '''
    query ($search: String) {
      Page (page: 1, perPage: 1) {
        media(search: $search, type: ANIME) {
          id title { romaji english native } synonyms meanScore format episodes status
          startDate { year month day } description isAdult genres
          tags { name category rank }
          relations { nodes { id title { romaji english } } }
          trailer { id site } externalLinks { site type url isDisabled }
          coverImage { large } siteUrl
        }
      }
    }
    '''
    response = requests.post(url=ANILIST_API_URI, json={'query': query, 'variables': {'search': anime_title}})
    if response.status_code == 200:
        data = response.json()
        tool_response = {}
        for media in data['data']['Page']['media']:
            tool_response['id'] = media['id']
            tool_response['titles'] = media['title']
            tool_response['synonyms'] = media['synonyms']
            tool_response['meanScore'] = media['meanScore']
            tool_response['format'] = media['format']
            tool_response['episodes'] = media['episodes']
            tool_response['status'] = media['status']
            tool_response['startDate'] = media['startDate']
            tool_response['description'] = media['description']
            tool_response['isAdult'] = media['isAdult']
            tool_response['genres'] = media['genres']
            tags = []
            for tag in media['tags']:
                if tag['rank'] >= 60:
                    tags.append({'Name': tag['name'], 'Category': tag['category']})
            tool_response['tags'] = tags
            tool_response['relations'] = media['relations']
            tool_response['trailer'] = media['trailer']
            tool_response['externalLinks'] = media['externalLinks']
            if media['isAdult']:
                tool_response['coverImage'] = ('''Imagem bloqueada por conter possível conteúdo adulto... Forneça a URL
                da página no AniList e dê a dica ao usuário, que caso apareça a mensagem "404 Page Not Found-Chan", 
                ele pode ir em "Settings>Anime & Manga>18+ Content" e ativar a visualização de conteúdo adulto.''')
            else:
                tool_response['coverImage'] = media['coverImage']
            tool_response['siteUrl'] = media['siteUrl']
        return tool_response
    else:
        return {'Error: ': f'{response.status_code}: {response.headers} {response.text}'}


@tool()
def anime_by_id(anime_id: int) -> dict:
    """Utiliza a API do AniList para buscar dados relevantes de um anime a partir de seu ID. Retorna informações
    úteis como sinopse, data de lançamento, gêneros, trailer, links de streaming, número de episódios, imagem de capa,
    status de lançamento, score, formato de lançamento, links oficiais, animes relacionados, e URL do AniList."""
    query = '''
    query ($id: Int) {
      Media (id: $id, type: ANIME) {
        id title { romaji english native } synonyms meanScore format episodes status
        startDate { year month day } description isAdult genres
        tags { name category rank }
        relations { nodes { id title { romaji english } } }
        trailer { id site } externalLinks { site type url isDisabled }
        coverImage { large } siteUrl
      }
    }
    '''
    response = requests.post(url=ANILIST_API_URI, json={'query': query, 'variables': {'id': anime_id}})
    if response.status_code == 200:
        data = response.json()
        tool_response = {}
        media = data['data']['Media']
        tool_response['id'] = media['id']
        tool_response['titles'] = media['title']
        tool_response['synonyms'] = media['synonyms']
        tool_response['meanScore'] = media['meanScore']
        tool_response['format'] = media['format']
        tool_response['episodes'] = media['episodes']
        tool_response['status'] = media['status']
        tool_response['startDate'] = media['startDate']
        tool_response['description'] = media['description']
        tool_response['isAdult'] = media['isAdult']
        tool_response['genres'] = media['genres']
        tags = []
        for tag in media['tags']:
            if tag['rank'] >= 60:
                tags.append({'Name': tag['name'], 'Category': tag['category']})
        tool_response['tags'] = tags
        tool_response['relations'] = media['relations']
        tool_response['trailer'] = media['trailer']
        tool_response['externalLinks'] = media['externalLinks']
        if media['isAdult']:
            tool_response['coverImage'] = ('''Imagem bloqueada por conter possível conteúdo adulto... Forneça a URL
            da página no AniList e dê a dica ao usuário, que caso apareça a mensagem "404 Page Not Found-Chan", 
            ele pode ir em "Settings>Anime & Manga>18+ Content" e ativar a visualização de conteúdo adulto.''')
        else:
            tool_response['coverImage'] = media['coverImage']
        tool_response['siteUrl'] = media['siteUrl']
        print(tool_response)
        return tool_response
    else:
        return {'Error: ': f'{response.status_code}: {response.headers} {response.text}'}
