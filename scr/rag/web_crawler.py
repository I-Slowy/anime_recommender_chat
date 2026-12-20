"""Crawler automático do guia de temporada mais recente do IntoxiAnime.

O fluxo é:
1. Acessa a página de categoria ``guia-da-temporada``;
2. Extrai os posts listados e escolhe o mais recente pela data de publicação;
3. Carrega o conteúdo completo do guia, salva nos arquivos do usuário e indexa
   os trechos na base vetorial isolada daquele usuário.
"""
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from constantes import INTOXIANIME_SEASON_GUIDE_URL
from scr.infra.infra_vector_db import user_vectorstore_count, vectorstore_save_document
from scr.rag.process_data import load_site, text_split

REQUEST_TIMEOUT_SECONDS = 30
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36 AnimeRecommenderChat/1.0"
)
DEFAULT_CHUNK_SIZE = 1500
DEFAULT_CHUNK_OVERLAP = 200


class SeasonGuideCrawlError(RuntimeError):
    """Erro ao acessar a categoria ou ao localizar o guia mais recente."""


@dataclass(frozen=True)
class SeasonGuide:
    title: str
    url: str
    published_at: Optional[datetime] = None


@dataclass(frozen=True)
class SeasonGuideResearchResult:
    guide: SeasonGuide
    chunks_indexed: int
    total_chunks: int


def _parse_datetime(raw_value: Optional[str]) -> Optional[datetime]:
    if not raw_value:
        return None
    value = raw_value.strip()
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _download_html(url: str) -> bytes:
    try:
        response = requests.get(
            url,
            timeout=REQUEST_TIMEOUT_SECONDS,
            headers={"User-Agent": USER_AGENT},
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise SeasonGuideCrawlError(f"Falha ao acessar {url}: {exc}") from exc
    # Usa o conteúdo bruto para que o BeautifulSoup detecte o charset da página.
    return response.content


def _clean_title(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def parse_latest_season_guide(html, base_url: str = INTOXIANIME_SEASON_GUIDE_URL) -> SeasonGuide:
    """Extrai da listagem da categoria o post de guia mais recente.

    Considera apenas links de posts dentro de ``<article>`` no mesmo domínio da
    categoria, evitando links de navegação, categorias e sidebars.
    """
    soup = BeautifulSoup(html, "html.parser")
    base_host = urlparse(base_url).netloc.lower()
    candidates = []
    seen_urls = set()

    for article in soup.select("article"):
        link = (
            article.select_one("h2.post-title a[href]")
            or article.select_one("h1.entry-title a[href]")
            or article.select_one("h3.post-title a[href]")
            or article.select_one(".post-title a[href]")
        )
        if link is None:
            continue

        href = (link.get("href") or "").strip()
        if not href:
            continue
        url = urljoin(base_url, href)
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            continue
        if parsed.netloc.lower() != base_host:
            continue
        if "/category/" in parsed.path:
            continue
        if url in seen_urls:
            continue
        seen_urls.add(url)

        title = _clean_title(link.get_text(" ", strip=True)) or _clean_title(link.get("title") or "")
        if not title:
            title = parsed.path.rstrip("/").rsplit("/", 1)[-1] or url

        time_el = article.select_one("time[datetime]") or article.select_one("time")
        published_at = None
        if time_el is not None:
            published_at = _parse_datetime(time_el.get("datetime") or time_el.get_text(" ", strip=True))

        candidates.append(SeasonGuide(title=title, url=url, published_at=published_at))

    if not candidates:
        raise SeasonGuideCrawlError(
            f"Nenhum guia de temporada foi encontrado em {base_url}."
        )

    def _sort_key(item):
        index, guide = item
        if guide.published_at is None:
            return (0, 0.0, -index)
        return (1, guide.published_at.timestamp(), -index)

    _, latest = max(enumerate(candidates), key=_sort_key)
    return latest


def find_latest_season_guide(category_url: str = INTOXIANIME_SEASON_GUIDE_URL) -> SeasonGuide:
    """Acessa a categoria do IntoxiAnime e retorna o guia de temporada mais recente."""
    html = _download_html(category_url)
    return parse_latest_season_guide(html, base_url=category_url)


def research_latest_season_guide(
    user_id: str,
    category_url: str = INTOXIANIME_SEASON_GUIDE_URL,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> SeasonGuideResearchResult:
    """Pesquisa o guia mais recente, salva o conteúdo e indexa na base do usuário."""
    guide = find_latest_season_guide(category_url)
    text = load_site(guide.url, user_id)
    if not text or not text.strip():
        raise SeasonGuideCrawlError(f"O guia mais recente ({guide.url}) não retornou conteúdo.")
    chunks = text_split(text, chunk_size, chunk_overlap)
    vectorstore_save_document(chunks, user_id)
    result = SeasonGuideResearchResult(
        guide=guide,
        chunks_indexed=len(chunks),
        total_chunks=user_vectorstore_count(user_id),
    )
    return result
