from typing import Optional

from langchain_community.vectorstores import FAISS
from langchain_core.tools import tool
from langchain_openai import OpenAIEmbeddings
from pydantic.v1 import BaseModel, Field

from constantes import DEFAULT_EMBEDDING_MODEL, FAISS_DB_PATH


class ReturnRetrieveArgs(BaseModel):
    query: str = Field(
        description=(
            'A string que contém a consulta de busca, utilizada para encontrar documentos '
            'semelhantes na base de dados vetorial. A consulta deve ser expressa de forma clara e '
            'concisa. A consulta deve ser formulada para maximizar a relevância dos resultados '
            'retornados pelo banco de dados de vetores.'
        )
    )
    k: Optional[int] = Field(default=4, description='Número de documentos a retornar. Padrão é 4.')


@tool(args_schema=ReturnRetrieveArgs)
def retrieve(query: str, k: Optional[int] = 4):
    '''Recupera documentos relevantes utilizando Max-Marginal-Relevance a partir de uma query fornecida. Retorna os
    documentos mais pertinentes e suas metadatas como uma string formatada.'''
    vectorstore = FAISS.load_local(
        FAISS_DB_PATH,
        OpenAIEmbeddings(model=DEFAULT_EMBEDDING_MODEL),
        allow_dangerous_deserialization=True
    )
    retrieved_docs = vectorstore.max_marginal_relevance_search(query=query, k=k, fetch_k=10)
    serialized = "\n\n".join(
        f"Source: {doc.metadata}\n" f"Content: {doc.page_content}"
        for doc in retrieved_docs
    )
    return serialized
