"""Testes de isolamento multiusuário e autenticação (não precisam de banco nem de API externa).

Execute com: .venv\\Scripts\\python.exe -m unittest discover -s tests -v
"""
import os
import shutil
import tempfile
import unittest
from unittest.mock import patch

from langchain_core.embeddings import Embeddings
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from constantes import user_thread_id, safe_user_id
from scr.ai import langchain_tools, llm_interaction
from scr.infra import infra_user_db, infra_vector_db
from scr.rag import process_data


class FakeEmbeddings(Embeddings):
    def __init__(self, model=None):
        pass

    def embed_documents(self, texts):
        return [[1.0, float(len(t) % 7 + 1), 0.25] for t in texts]

    def embed_query(self, text):
        return [1.0, float(len(text) % 7 + 1), 0.25]


class PasswordAndValidationTests(unittest.TestCase):
    def test_hash_and_verify_password(self):
        encoded = infra_user_db.hash_password("senhaSegura123")
        self.assertNotEqual(encoded, infra_user_db.hash_password("senhaSegura123"))
        self.assertTrue(infra_user_db.verify_password("senhaSegura123", encoded))
        self.assertFalse(infra_user_db.verify_password("senhaErrada123", encoded))
        self.assertFalse(infra_user_db.verify_password("senhaSegura123", "formato-invalido"))

    def test_validation(self):
        self.assertEqual(infra_user_db.validate_username("  ash_ketchum  "), "ash_ketchum")
        with self.assertRaises(infra_user_db.AuthError):
            infra_user_db.validate_username("ab")
        with self.assertRaises(infra_user_db.AuthError):
            infra_user_db.validate_username("nome com espaco")
        self.assertEqual(infra_user_db.validate_password("12345678"), "12345678")
        with self.assertRaises(infra_user_db.AuthError):
            infra_user_db.validate_password("curta")


class UserIsolationTests(unittest.TestCase):
    def test_distinct_threads_and_safe_paths(self):
        self.assertNotEqual(user_thread_id("user-a"), user_thread_id("user-b"))
        self.assertNotEqual(
            infra_vector_db.get_user_vectorstore_path("user-a"),
            infra_vector_db.get_user_vectorstore_path("user-b"),
        )
        self.assertNotIn("..", safe_user_id("../../etc"))
        with self.assertRaises(ValueError):
            safe_user_id("   ")

    def test_vectorstore_and_agent_tool_are_isolated_per_user(self):
        tmp = tempfile.mkdtemp(prefix="arc_test_faiss_")
        try:
            with patch.object(infra_vector_db, "FAISS_DB_PATH", tmp), \
                    patch.object(infra_vector_db, "OpenAIEmbeddings", FakeEmbeddings):
                infra_vector_db.vectorstore_save_document(
                    ["Anime X da temporada de inverno", "Guia de animes de janeiro"], "alice"
                )
                infra_vector_db.vectorstore_save_document(
                    ["Somente o bob conhece este anime secreto"], "bob"
                )

                self.assertEqual(infra_vector_db.user_vectorstore_count("alice"), 2)
                self.assertEqual(infra_vector_db.user_vectorstore_count("bob"), 1)
                self.assertEqual(infra_vector_db.user_vectorstore_count("carol"), 0)

                alice_result = infra_vector_db.mmr_search(
                    "anime de inverno", k=2, fetch_k=2, user_id="alice"
                )
                bob_result = infra_vector_db.mmr_search(
                    "anime secreto", k=1, fetch_k=1, user_id="bob"
                )
                self.assertIn("Anime X", alice_result)
                self.assertNotIn("secreto", alice_result)
                self.assertIn("Somente o bob", bob_result)
                self.assertNotIn("Anime X", bob_result)

                carol_result = infra_vector_db.mmr_search("qualquer", user_id="carol")
                self.assertEqual(carol_result, infra_vector_db.NO_DOCUMENTS_MESSAGE)

                # a tool do agente de cada usuário consulta apenas a própria base
                alice_tools = {t.name: t for t in langchain_tools.get_tools("alice")}
                bob_tools = {t.name: t for t in langchain_tools.get_tools("bob")}
                self.assertIsNot(alice_tools["mmr_retriever"], bob_tools["mmr_retriever"])
                alice_tool_result = alice_tools["mmr_retriever"].invoke(
                    {"query": "anime de inverno", "k": 2, "fetch_k": 2}
                )
                bob_tool_result = bob_tools["mmr_retriever"].invoke(
                    {"query": "anime secreto", "k": 1, "fetch_k": 1}
                )
                self.assertIn("Anime X", alice_tool_result)
                self.assertNotIn("secreto", alice_tool_result)
                self.assertIn("Somente o bob", bob_tool_result)
                self.assertNotIn("Anime X", bob_tool_result)
                with self.assertRaises(ValueError):
                    infra_vector_db.mmr_search("qualquer")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_chat_files_are_stored_per_user(self):
        tmp = tempfile.mkdtemp(prefix="arc_test_files_")
        try:
            with patch.object(process_data, "CHAT_FILES_PATH", tmp):
                alice_file = process_data.save_text_as_file("conteudo da alice", "guia.txt", "alice")
                bob_file = process_data.save_text_as_file("conteudo do bob", "guia.txt", "bob")
                self.assertNotEqual(alice_file, bob_file)
                with open(alice_file, encoding="utf-8") as f:
                    self.assertEqual(f.read(), "conteudo da alice")
                with open(bob_file, encoding="utf-8") as f:
                    self.assertEqual(f.read(), "conteudo do bob")
                self.assertNotEqual(
                    process_data.get_user_chat_files_path("alice"),
                    process_data.get_user_chat_files_path("bob"),
                )
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class ChatHistoryTests(unittest.TestCase):
    class FakeChat:
        def __init__(self, log, role):
            self.log, self.role = log, role

        def markdown(self, text):
            self.log.append((self.role, text))

    class FakeStreamlit:
        def __init__(self):
            self.log = []

        def chat_message(self, role):
            return ChatHistoryTests.FakeChat(self.log, role)

    class FakeCheckpointer:
        def __init__(self, checkpoint):
            self.checkpoint = checkpoint

        def get(self, config):
            return self.checkpoint

    def test_load_messages_filters_tools_and_empty_messages(self):
        fake_st = self.FakeStreamlit()
        checkpoint = {
            "channel_values": {
                "messages": [
                    HumanMessage(content="Qual anime assistir?"),
                    AIMessage(content="Recomendo X."),
                    ToolMessage(content="dados da tool", tool_call_id="1", name="anime_searcher"),
                    AIMessage(content=[{"type": "text", "text": "Resposta em blocos"}]),
                    AIMessage(content=""),
                ]
            }
        }
        with patch.object(llm_interaction, "st", fake_st), \
                patch.object(llm_interaction, "PostgresSaver",
                             lambda pool: self.FakeCheckpointer(checkpoint)):
            llm_interaction.load_chat(agent=None, pool=object(), user_id="u1", thread_id="user-u1")
        self.assertEqual(
            fake_st.log,
            [
                ("human", "Qual anime assistir?"),
                ("ai", "Recomendo X."),
                ("ai", "Resposta em blocos"),
            ],
        )

    def test_load_chat_initializes_new_user_thread(self):
        fake_st = self.FakeStreamlit()
        with patch.object(llm_interaction, "st", fake_st), \
                patch.object(llm_interaction, "PostgresSaver",
                             lambda pool: self.FakeCheckpointer(None)), \
                patch.object(llm_interaction, "initialize_chat") as init_mock:
            llm_interaction.load_chat(agent=None, pool=object(), user_id="u1", thread_id="user-u1")
        init_mock.assert_called_once()


if __name__ == "__main__":
    unittest.main()
