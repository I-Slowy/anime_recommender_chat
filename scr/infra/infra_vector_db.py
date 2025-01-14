from langchain_community.vectorstores.faiss import FAISS
from langchain_openai import OpenAIEmbeddings

from constantes import DEFAULT_EMBEDDING_MODEL, FAISS_DB_PATH


def vectorstore_save_document(text_list):
    embeddings_model = OpenAIEmbeddings(model=DEFAULT_EMBEDDING_MODEL)
    vectorstore = FAISS.from_texts(
        embedding=embeddings_model,
        texts=text_list
    )
    vectorstore.save_local(FAISS_DB_PATH)
    return vectorstore


def search(query):
    vectorstore = FAISS.load_local(
        FAISS_DB_PATH,
        OpenAIEmbeddings(model=DEFAULT_EMBEDDING_MODEL),
        allow_dangerous_deserialization=True
    )
    vectorstore.as_retriever(search_kwargs={"k": 2})
    resultados = vectorstore.similarity_search(query, k=2)
    return resultados
