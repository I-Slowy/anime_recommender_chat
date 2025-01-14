import os
from langchain_text_splitters import RecursiveCharacterTextSplitter

from docling.document_converter import DocumentConverter

from constantes import CHAT_FILES_PATH


def save_text_as_file(text, file_name):
    file_path = os.path.join(os.getcwd(), CHAT_FILES_PATH, file_name)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(text)


def load_site():
    source = "https://www.intoxianime.com/2024/11/guia-de-novos-animes-de-janeiro-2025/"
    converter = DocumentConverter()
    result = converter.convert(source)
    markdown_result = result.document.export_to_markdown()
    save_text_as_file(markdown_result, 'guia-de-novos-animes-de-janeiro-2025.txt')
    return markdown_result


def text_split(text, chunk_size=1000, chunk_overlap=100):
    char_split = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=['\n\n', '\n', '.', '?', ' ', '']
    )
    return char_split.split_text(text)
