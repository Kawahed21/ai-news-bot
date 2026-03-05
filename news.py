import feedparser
import hashlib
from datetime import datetime, timezone

FEEDS = {
    "TechCrunch AI":     "https://techcrunch.com/category/artificial-intelligence/feed/",
    "The Verge AI":      "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
    "VentureBeat AI":    "https://venturebeat.com/ai/feed/",
    "Ars Technica":      "https://feeds.arstechnica.com/arstechnica/technology-lab",
    "MIT Tech Review":   "https://www.technologyreview.com/feed/",
    "Wired AI":          "https://www.wired.com/feed/category/artificial-intelligence/latest/rss",
    "HuggingFace Blog":  "https://huggingface.co/blog/feed.xml",
    "Google AI Blog":    "https://blog.google/technology/ai/rss/",
}


def article_id(entry) -> str:
    """Stable unique ID for an article."""
    key = entry.get("link") or entry.get("id") or entry.get("title", "")
    return hashlib.md5(key.encode()).hexdigest()


def fetch_feed(source_name: str, url: str, seen_ids: set, limit: int = 3) -> list[dict]:
    """Fetch articles from one RSS feed, skip already-seen ones."""
    try:
        feed = feedparser.parse(url)
    except Exception:
        return []

    articles = []
    for entry in feed.entries[:10]:
        aid = article_id(entry)
        if aid in seen_ids:
            continue
        articles.append({
            "id":      aid,
            "source":  source_name,
            "title":   entry.get("title", "No title").strip(),
            "link":    entry.get("link", ""),
            "summary": _clean_summary(entry.get("summary", "")),
        })
        if len(articles) >= limit:
            break
    return articles


def fetch_all(seen_ids: set, per_feed: int = 2) -> list[dict]:
    """Fetch fresh articles from all feeds."""
    results = []
    for name, url in FEEDS.items():
        results.extend(fetch_feed(name, url, seen_ids, limit=per_feed))
    return results


def _clean_summary(text: str) -> str:
    """Strip HTML tags and truncate."""
    import re
    text = re.sub(r"<[^>]+>", "", text)
    text = text.strip()
    return text[:200] + "…" if len(text) > 200 else text


def format_article(article: dict) -> str:
    return (
        f"📰 *{_escape(article['title'])}*\n"
        f"🔗 [{_escape(article['source'])}]({article['link']})\n"
        f"_{_escape(article['summary'])}_"
    )


def _escape(text: str) -> str:
    """Escape Markdown v2 special chars."""
    for ch in r"\_*[]()~`>#+-=|{}.!":
        text = text.replace(ch, f"\\{ch}")
    return text
