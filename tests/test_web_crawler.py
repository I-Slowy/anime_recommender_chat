"""Testes do crawler automático do guia de temporada mais recente do IntoxiAnime."""
import unittest
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

from scr.ai import langchain_tools
from scr.rag import web_crawler

CATEGORY_HTML = """
<html><body>
<article id="post-1">
  <h2 class="post-title entry-title">
    <a href="/2025/09/guia-de-novos-animes-de-outubro-2025/">Guia de Novos Animes de Outubro 2025</a>
  </h2>
  <time class="published" datetime="2025-09-08T18:28:50-03:00">setembro 8, 2025</time>
</article>
<article id="post-2">
  <h2 class="post-title entry-title">
    <a href="https://www.intoxianime.com/2026/11/guia-de-novos-animes-de-janeiro-2027/">
      Guia de Novos Animes de Janeiro 2027
    </a>
  </h2>
  <time class="published" datetime="2026-11-28T14:08:51-03:00">novembro 28, 2026</time>
</article>
<article id="post-3">
  <h2 class="post-title entry-title">
    <a href="/2026/05/guia-de-novos-animes-de-julho-2026/">Guia de Novos Animes de Julho 2026</a>
  </h2>
  <time class="published" datetime="2026-05-30T18:03:25-03:00">maio 30, 2026</time>
</article>
<a href="/category/guia-da-temporada/">Categoria</a>
</body></html>
"""


class ParseLatestGuideTests(unittest.TestCase):
    def test_picks_newest_guide_by_publication_date(self):
        guide = web_crawler.parse_latest_season_guide(CATEGORY_HTML)
        self.assertEqual(guide.title, "Guia de Novos Animes de Janeiro 2027")
        self.assertEqual(
            guide.url,
            "https://www.intoxianime.com/2026/11/guia-de-novos-animes-de-janeiro-2027/",
        )
        self.assertEqual(
            guide.published_at,
            datetime(2026, 11, 28, 17, 8, 51, tzinfo=timezone.utc),
        )

    def test_resolves_relative_post_link_and_ignores_category_links(self):
        html = """
        <html><body>
        <article>
          <h2 class="post-title entry-title"><a href="/2026/03/guia-de-abril-2026/">Guia de Abril 2026</a></h2>
          <time datetime="2026-03-01T13:46:23-03:00">março 1, 2026</time>
        </article>
        </body></html>
        """
        guide = web_crawler.parse_latest_season_guide(html)
        self.assertEqual(
            guide.url,
            "https://www.intoxianime.com/2026/03/guia-de-abril-2026/",
        )
        self.assertEqual(guide.title, "Guia de Abril 2026")

    def test_raises_when_category_has_no_posts(self):
        with self.assertRaises(web_crawler.SeasonGuideCrawlError):
            web_crawler.parse_latest_season_guide("<html><body></body></html>")

    def test_find_latest_season_guide_downloads_category_page(self):
        fake_response = MagicMock()
        fake_response.content = CATEGORY_HTML.encode("utf-8")
        fake_response.raise_for_status.return_value = None
        with patch.object(web_crawler.requests, "get", return_value=fake_response) as get_mock:
            guide = web_crawler.find_latest_season_guide()
        get_mock.assert_called_once()
        self.assertEqual(get_mock.call_args.args[0], web_crawler.INTOXIANIME_SEASON_GUIDE_URL)
        self.assertIn("janeiro-2027", guide.url)

    def test_download_error_is_wrapped(self):
        with patch.object(web_crawler.requests, "get", side_effect=web_crawler.requests.ConnectionError("offline")):
            with self.assertRaises(web_crawler.SeasonGuideCrawlError):
                web_crawler.find_latest_season_guide()


class ResearchLatestGuideTests(unittest.TestCase):
    def test_research_loads_splits_and_indexes_for_user(self):
        guide = web_crawler.SeasonGuide(
            title="Guia de Novos Animes de Janeiro 2027",
            url="https://www.intoxianime.com/2026/11/guia-de-novos-animes-de-janeiro-2027/",
            published_at=datetime(2026, 11, 28, 17, 8, 51, tzinfo=timezone.utc),
        )
        with patch.object(web_crawler, "find_latest_season_guide", return_value=guide) as find_mock, \
                patch.object(web_crawler, "load_site", return_value="conteúdo do guia") as load_mock, \
                patch.object(web_crawler, "text_split", return_value=["trecho 1", "trecho 2"]) as split_mock, \
                patch.object(web_crawler, "vectorstore_save_document") as save_mock, \
                patch.object(web_crawler, "user_vectorstore_count", return_value=2) as count_mock:
            result = web_crawler.research_latest_season_guide("alice")

        find_mock.assert_called_once_with(web_crawler.INTOXIANIME_SEASON_GUIDE_URL)
        load_mock.assert_called_once_with(guide.url, "alice")
        split_mock.assert_called_once_with("conteúdo do guia", 1500, 200)
        save_mock.assert_called_once_with(["trecho 1", "trecho 2"], "alice")
        count_mock.assert_called_once_with("alice")
        self.assertEqual(result.guide, guide)
        self.assertEqual(result.chunks_indexed, 2)
        self.assertEqual(result.total_chunks, 2)

    def test_research_rejects_empty_guide_content(self):
        guide = web_crawler.SeasonGuide(title="Guia vazio", url="https://www.intoxianime.com/vazio/")
        with patch.object(web_crawler, "find_latest_season_guide", return_value=guide), \
                patch.object(web_crawler, "load_site", return_value="   "), \
                patch.object(web_crawler, "vectorstore_save_document") as save_mock:
            with self.assertRaises(web_crawler.SeasonGuideCrawlError):
                web_crawler.research_latest_season_guide("alice")
        save_mock.assert_not_called()


class SeasonGuideToolTests(unittest.TestCase):
    def test_tool_reports_guide_and_indexed_chunks(self):
        result = web_crawler.SeasonGuideResearchResult(
            guide=web_crawler.SeasonGuide(
                title="Guia de Novos Animes de Janeiro 2027",
                url="https://www.intoxianime.com/2026/11/guia-de-novos-animes-de-janeiro-2027/",
                published_at=datetime(2026, 11, 28, 17, 8, 51, tzinfo=timezone.utc),
            ),
            chunks_indexed=12,
            total_chunks=12,
        )
        with patch.object(langchain_tools, "research_latest_season_guide", return_value=result) as research_mock:
            tool = langchain_tools.create_season_guide_researcher_tool("alice")
            output = tool.invoke({})
        research_mock.assert_called_once_with("alice")
        self.assertIn("Guia de Novos Animes de Janeiro 2027", output)
        self.assertIn("janeiro-2027", output)
        self.assertIn("12", output)
        self.assertIn("mmr_retriever", output)

    def test_tool_returns_error_message_instead_of_raising(self):
        with patch.object(
            langchain_tools,
            "research_latest_season_guide",
            side_effect=web_crawler.SeasonGuideCrawlError("site fora do ar"),
        ):
            tool = langchain_tools.create_season_guide_researcher_tool("alice")
            output = tool.invoke({})
        self.assertIn("Não foi possível", output)
        self.assertIn("site fora do ar", output)

    def test_tools_include_isolated_season_guide_researcher(self):
        alice_tools = {t.name: t for t in langchain_tools.get_tools("alice")}
        bob_tools = {t.name: t for t in langchain_tools.get_tools("bob")}
        self.assertIn("season_guide_researcher", alice_tools)
        self.assertIn("season_guide_researcher", bob_tools)
        self.assertIsNot(alice_tools["season_guide_researcher"], bob_tools["season_guide_researcher"])


if __name__ == "__main__":
    unittest.main()
