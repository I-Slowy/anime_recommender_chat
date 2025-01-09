from langchain_community.vectorstores.faiss import FAISS
from langchain_openai import OpenAIEmbeddings
import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'


def vectorstore_save_document(text_list):
    embeddings_model = OpenAIEmbeddings(model='text-embedding-3-small')
    vectorstore = FAISS.from_texts(
        embedding=embeddings_model,
        texts=text_list
    )
    vectorstore.save_local('rag/faiss_bd')
    return vectorstore


def search(query):
    vectorstore = FAISS.load_local('rag/faiss_bd', OpenAIEmbeddings(model='text-embedding-3-small'),
                                   allow_dangerous_deserialization=True)
    vectorstore.as_retriever(search_kwargs={"k": 2})
    resultados = vectorstore.similarity_search(query, k=2)
    return resultados
