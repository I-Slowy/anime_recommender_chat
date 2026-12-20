import os

import faiss
from langchain_community.vectorstores.faiss import FAISS
from langchain_openai import OpenAIEmbeddings

from constantes import DEFAULT_EMBEDDING_MODEL, FAISS_DB_PATH, safe_user_id

NO_DOCUMENTS_MESSAGE = (
    "Nenhum documento foi carregado na base de conhecimento deste usuário ainda. "
    "Peça ao usuário para carregar um site na página 'Retriever Config'."
)


def get_user_vectorstore_path(user_id: str) -> str:
    """Cada usuário tem seu próprio diretório de índice FAISS."""
    return os.path.join(FAISS_DB_PATH, f"user_{safe_user_id(user_id)}")


def _embeddings():
    return OpenAIEmbeddings(model=DEFAULT_EMBEDDING_MODEL)


def vectorstore_save_document(text_list, user_id):
    if not text_list:
        raise ValueError("Não há texto para indexar.")
    path = get_user_vectorstore_path(user_id)
    os.makedirs(path, exist_ok=True)
    vectorstore = FAISS.from_texts(text_list, _embeddings())
    vectorstore.save_local(path)


def user_vectorstore_count(user_id) -> int:
    """Retorna a quantidade de trechos indexados na base do usuário (0 se não existir)."""
    index_file = os.path.join(get_user_vectorstore_path(user_id), "index.faiss")
    if not os.path.exists(index_file):
        return 0
    try:
        return int(faiss.read_index(index_file).ntotal)
    except Exception:
        return 0


def load_user_vectorstore(user_id):
    path = get_user_vectorstore_path(user_id)
    if not os.path.exists(os.path.join(path, "index.faiss")):
        return None
    return FAISS.load_local(
        path,
        _embeddings(),
        allow_dangerous_deserialization=True
    )


def search(query, k=3, *, user_id):
    vectorstore = load_user_vectorstore(user_id)
    if vectorstore is None:
        return []
    return vectorstore.similarity_search(query, k=k)


def mmr_search(query, k=5, fetch_k=20, user_id=None):
    if user_id is None:
        raise ValueError("user_id é obrigatório para consultar a base vetorial.")
    vectorstore = load_user_vectorstore(user_id)
    if vectorstore is None:
        return NO_DOCUMENTS_MESSAGE
    retrieved_docs = vectorstore.max_marginal_relevance_search(query=query, k=k, fetch_k=fetch_k)
    serialized_response = "\n\n".join(
        f"Source: {doc.metadata}\n" f"Content: {doc.page_content}"
        for doc in retrieved_docs
    )
    return serialized_response
