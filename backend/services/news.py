"""
News service — fetches top headlines from NewsAPI.
Docs: https://newsapi.org/docs/endpoints/top-headlines

Falls back to Google News RSS if the API key is not set.
"""
import httpx
import feedparser
from schemas import NewsArticle
from config import get_settings

_NEWSAPI_BASE = "https://newsapi.org/v2/top-headlines"
_GOOGLE_RSS = "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en"


async def fetch_headlines() -> list[NewsArticle]:
    settings = get_settings()
    if settings.news_api_key:
        return await _from_newsapi(settings)
    return await _from_rss()


async def _from_newsapi(settings) -> list[NewsArticle]:
    params = {
        "apiKey": settings.news_api_key,
        "country": settings.news_country,
        "pageSize": settings.news_max_articles,
    }
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(_NEWSAPI_BASE, params=params)
        resp.raise_for_status()
        data = resp.json()

    articles = []
    for a in data.get("articles", []):
        articles.append(NewsArticle(
            title=a.get("title", "Untitled"),
            source=a.get("source", {}).get("name", "Unknown"),
            url=a.get("url", ""),
            published_at=a.get("publishedAt"),
        ))
    return articles[: settings.news_max_articles]


async def _from_rss() -> list[NewsArticle]:
    """Zero-key fallback: parse Google News RSS feed with feedparser."""
    settings = get_settings()
    feed = feedparser.parse(_GOOGLE_RSS)
    articles = []
    for entry in feed.entries[: settings.news_max_articles]:
        articles.append(NewsArticle(
            title=entry.get("title", "Untitled"),
            source="Google News",
            url=entry.get("link", ""),
            published_at=entry.get("published"),
        ))
    return articles
