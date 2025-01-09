import os
from langchain_text_splitters import RecursiveCharacterTextSplitter

from docling.document_converter import DocumentConverter


def save_text_as_file(text, file_name):
    file_path = os.path.join(os.getcwd(), 'rag/chat_files', file_name)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(text)


def load_site():
    source = "https://www.intoxianime.com/2024/11/guia-de-novos-animes-de-janeiro-2025/"
    converter = DocumentConverter()
    result = converter.convert(source)
    save_text_as_file(result.document.export_to_markdown(), 'guia-de-novos-animes-de-janeiro-2025.txt')
    print(result.document.export_to_markdown())
    return result


def text_split(text, chunk_size=1000, chunk_overlap=100):
    char_split = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=['\n\n', '\n', '.', '?', ' ', '']
    )
    return char_split.split_text(text)
