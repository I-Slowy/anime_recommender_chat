from langchain_community.vectorstores.faiss import FAISS
from langchain_openai import OpenAIEmbeddings

from constantes import DEFAULT_EMBEDDING_MODEL, FAISS_DB_PATH


def vectorstore_save_document(text_list):
    vectorstore = FAISS.from_texts(
        text_list,
        OpenAIEmbeddings(model=DEFAULT_EMBEDDING_MODEL)
    )
    vectorstore.save_local(FAISS_DB_PATH)


def search(query, k=3):
    vectorstore = FAISS.load_local(
        FAISS_DB_PATH,
        OpenAIEmbeddings(model=DEFAULT_EMBEDDING_MODEL),
        allow_dangerous_deserialization=True
    )
    resultados = vectorstore.similarity_search(query, k=k)
    return resultados


def mmr_search(query, k=5, fetch_k=20):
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
