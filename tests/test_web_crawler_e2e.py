"""Testes E2E reais do crawler do guia de temporada do IntoxiAnime.

Estes testes acessam a internet e executam o fluxo completo (descoberta na
categoria, download/conversão da página do guia, chunking e indexação FAISS).
Por padrão ficam ignorados para não deixar a suíte padrão dependente de rede.
Para executá-los:

    PowerShell:
        $env:RUN_E2E="1"; .venv\\Scripts\\python.exe -m unittest tests.test_web_crawler_e2e -v

    Bash:
        RUN_E2E=1 .venv/bin/python -m unittest tests.test_web_crawler_e2e -v
"""
import os
import shutil
import tempfile
import unittest
from datetime import datetime
from unittest.mock import patch
from urllib.parse import urlparse

import faiss
import requests
from langchain_core.embeddings import Embeddings

from scr.infra import infra_vector_db
from scr.rag import process_data, web_crawler

RUN_E2E = os.getenv("RUN_E2E") == "1"
E2E_SKIP_REASON = "Teste E2E real (rede + Docling). Defina RUN_E2E=1 para executar."


class FakeEmbeddings(Embeddings):
    """Embeddings determinísticos para validar a indexação sem chamar a OpenAI."""

    def __init__(self, model=None):
        pass

    def embed_documents(self, texts):
        return [[1.0, float(len(t) % 7 + 1), 0.25] for t in texts]

    def embed_query(self, text):
        return [1.0, float(len(text) % 7 + 1), 0.25]


@unittest.skipUnless(RUN_E2E, E2E_SKIP_REASON)
class SeasonGuideCrawlerE2ETests(unittest.TestCase):
    def test_live_category_discovery_returns_valid_latest_guide(self):
        guide = web_crawler.find_latest_season_guide()

        self.assertTrue(guide.title.strip())
        self.assertIsInstance(guide.published_at, datetime)

        parsed = urlparse(guide.url)
        self.assertEqual(parsed.scheme, "https")
        self.assertEqual(parsed.netloc, "www.intoxianime.com")
        self.assertNotIn("/category/", parsed.path)

        response = requests.get(
            guide.url,
            timeout=web_crawler.REQUEST_TIMEOUT_SECONDS,
            headers={"User-Agent": web_crawler.USER_AGENT},
        )
        self.assertEqual(response.status_code, 200)

        html = response.content.decode("utf-8", errors="ignore")
        self.assertIn(guide.title, html)
        self.assertIn("Sinopse", html)

    def test_live_research_crawls_saves_and_indexes_latest_guide(self):
        tmp = tempfile.mkdtemp(prefix="arc_e2e_crawler_")
        try:
            chat_files_dir = os.path.join(tmp, "chat_files")
            faiss_dir = os.path.join(tmp, "faiss_bd")
            with patch.object(process_data, "CHAT_FILES_PATH", chat_files_dir), \
                    patch.object(infra_vector_db, "FAISS_DB_PATH", faiss_dir), \
                    patch.object(infra_vector_db, "OpenAIEmbeddings", FakeEmbeddings):
                result = web_crawler.research_latest_season_guide("e2e-user")

                user_chat_dir = os.path.join(chat_files_dir, "user_e2e-user")
                stored_files = os.listdir(user_chat_dir) if os.path.isdir(user_chat_dir) else []
                index_file = os.path.join(faiss_dir, "user_e2e-user", "index.faiss")
                self.assertTrue(os.path.exists(index_file), "Índice FAISS do usuário não foi criado.")
                indexed_vectors = int(faiss.read_index(index_file).ntotal)

                retrieved = infra_vector_db.mmr_search(
                    "animes da temporada", k=3, fetch_k=5, user_id="e2e-user"
                )

            self.assertTrue(result.guide.title.strip())
            self.assertIn("intoxianime.com", result.guide.url)
            self.assertGreater(result.chunks_indexed, 0)
            self.assertEqual(result.total_chunks, result.chunks_indexed)
            self.assertEqual(result.total_chunks, indexed_vectors)

            self.assertEqual(len(stored_files), 1)
            self.assertTrue(stored_files[0].endswith(".md"))
            saved_path = os.path.join(user_chat_dir, stored_files[0])
            with open(saved_path, encoding="utf-8") as saved_file:
                saved_content = saved_file.read()
            self.assertGreater(len(saved_content), 1000)
            self.assertIn("Sinopse", saved_content)

            self.assertIn("Content:", retrieved)
            self.assertNotEqual(retrieved, infra_vector_db.NO_DOCUMENTS_MESSAGE)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
