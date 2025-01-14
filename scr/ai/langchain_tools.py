from typing import Optional

from langchain_community.vectorstores import FAISS
from langchain_core.tools import tool
from langchain_openai import OpenAIEmbeddings
from pydantic.v1 import BaseModel, Field

from constantes import DEFAULT_EMBEDDING_MODEL, FAISS_DB_PATH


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
