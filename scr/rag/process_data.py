import os
import re
from datetime import datetime
from urllib.parse import urlparse

from langchain_text_splitters import RecursiveCharacterTextSplitter

from docling.document_converter import DocumentConverter

from constantes import CHAT_FILES_PATH, safe_user_id


def get_user_chat_files_path(user_id: str) -> str:
    """Cada usuário tem seu próprio diretório de arquivos de chat."""
    return os.path.join(CHAT_FILES_PATH, f"user_{safe_user_id(user_id)}")


def save_text_as_file(text, file_name, user_id):
    user_dir = get_user_chat_files_path(user_id)
    os.makedirs(user_dir, exist_ok=True)
    safe_name = os.path.basename(file_name) or "documento.md"
    file_path = os.path.join(user_dir, safe_name)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(text)
    return file_path


def _file_name_from_source(source: str) -> str:
    parsed = urlparse(source)
    stem = f"{parsed.netloc}{parsed.path}".strip("/") or "documento"
    stem = re.sub(r"[^A-Za-z0-9]+", "-", stem).strip("-").lower()[:80] or "documento"
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"{stem}-{timestamp}.md"


def load_site(source, user_id):
    converter = DocumentConverter()
    result = converter.convert(source)
    markdown_result = result.document.export_to_markdown()
    save_text_as_file(markdown_result, _file_name_from_source(source), user_id)
    return markdown_result


def text_split(text, chunk_size=1000, chunk_overlap=100):
    char_split = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=['\n\n', '\n', '.', '?', ' ', '']
    )
    return char_split.split_text(text)
