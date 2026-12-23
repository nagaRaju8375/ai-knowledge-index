import httpx
from bs4 import BeautifulSoup
from app.config import settings


class URLFetchError(Exception):
    pass


async def fetch_url_content(url: str) -> tuple[str, str]:
    """
    Fetches a web page server-side and returns (title, cleaned_text).
    """
    headers = {"User-Agent": "AIKnowledgeInbox/1.0 (+https://example.com)"}
    try:
        async with httpx.AsyncClient(
            timeout=settings.request_timeout_seconds,
            follow_redirects=True,
        ) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise URLFetchError(f"Failed to fetch URL: {exc}") from exc

    content_type = response.headers.get("content-type", "")
    if "text/html" not in content_type and "text/plain" not in content_type:
        raise URLFetchError(f"Unsupported content type: {content_type}")

    if "text/plain" in content_type:
        text = response.text.strip()
        if not text:
            raise URLFetchError("The fetched URL returned empty text.")
        return url, text

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]):
        tag.decompose()

    title = soup.title.string.strip() if soup.title and soup.title.string else url
    text = " ".join(soup.get_text(separator=" ").split())

    if len(text) < 20:
        raise URLFetchError("Could not extract meaningful text from the URL.")

    return title, text
