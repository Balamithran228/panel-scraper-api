import httpx
from urllib.parse import urlparse

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)


def _get_referer(url: str) -> str:
    """Extract origin from URL to use as Referer."""
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}/"


async def download_images(image_urls):

    images = []
    total = len(image_urls)
    print(f"[downloader] Downloading {total} images...")

    async with httpx.AsyncClient(follow_redirects=True, timeout=30) as client:

        for i, url in enumerate(image_urls, 1):
            try:
                headers = {
                    "User-Agent": USER_AGENT,
                    "Referer": _get_referer(url),
                }
                response = await client.get(url, headers=headers)
                if response.status_code == 200:
                    images.append(response.content)
                    print(f"  [{i}/{total}] OK: {url[:80]}")
                else:
                    print(f"  [{i}/{total}] HTTP {response.status_code}: {url[:80]}")
            except Exception as e:
                print(f"  [{i}/{total}] FAIL: {url[:80]} - {e}")

    print(f"[downloader] Downloaded {len(images)}/{total} images")
    return images
