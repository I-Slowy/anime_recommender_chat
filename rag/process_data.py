import os
import streamlit as st
from time import sleep
from langchain_community.document_loaders import WebBaseLoader
from fake_useragent import UserAgent
from docling.document_converter import DocumentConverter

def save_text_as_file(text, file_name):
    file_path = os.path.join(os.getcwd(), 'chat_files', file_name)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(text)

def load_site_docling():
    source = "https://www.intoxianime.com/2024/11/guia-de-novos-animes-de-janeiro-2025/"  # PDF path or URL
    converter = DocumentConverter()
    result = converter.convert(source)
    save_text_as_file(result.document.export_to_markdown(), 'guia-de-novos-animes-de-janeiro-2025-2.txt')
    print(result.document.export_to_markdown())  # output: "### Docling Technical Report[...]"

def load_site():
    url = "https://www.intoxianime.com/2024/11/guia-de-novos-animes-de-janeiro-2025/"
    document = ''
    for i in range(5):
        try:
            os.environ['USER_AGENT'] = UserAgent().random
            loader = WebBaseLoader(url, raise_for_status=True)
            list_docs = loader.load()
            document = '\n\n'.join(doc.page_content for doc in list_docs)
            break
        except Exception as e:
            print(e)
            print(f"Retrying {i+1}...")
            sleep(3)
            continue
    if document == '':
        st.error(f'Could not load the site: {url}')
        st.stop()
    save_text_as_file(document, 'guia-de-novos-animes-de-janeiro-2025.txt')
    return document