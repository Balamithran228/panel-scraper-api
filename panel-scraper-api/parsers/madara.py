import httpx
from bs4 import BeautifulSoup
from .base import BaseParser

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
}


class MadaraParser(BaseParser):

    async def get_pages(self, url: str, config: dict = None):

        selector = ".reading-content img"
        if config and "selector" in config:
            selector = config["selector"]

        print(f"[madara] Fetching: {url}")
        print(f"[madara] Using selector: {selector}")

        async with httpx.AsyncClient(headers=HEADERS, follow_redirects=True, timeout=30) as client:
            response = await client.get(url)

        if response.status_code != 200:
            print(f"[madara] HTTP {response.status_code} for {url}")
            return []

        soup = BeautifulSoup(response.text, "html.parser")

        images = soup.select(selector)
        print(f"[madara] Found {len(images)} images")

        urls = []
        for img in images:
            src = img.get("data-src") or img.get("src")
            if src:
                src = src.strip()
                urls.append(src)
                print(f"  [madara] {src[:80]}")

        return urls
