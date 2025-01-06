from langchain_text_splitters import RecursiveCharacterTextSplitter
from process_data import load_site


chunk_size= 1000
chunk_overlap= 100
load_site()

char_split = RecursiveCharacterTextSplitter(
    chunk_size=chunk_size,
    chunk_overlap=chunk_overlap,
    separators=['\n\n', '\n', '.', '?', ' ', '']
)

char_split.split_text(load_site())
