from playwright.async_api import async_playwright
from .base import BaseParser


class AsuraParser(BaseParser):

    async def get_pages(self, url: str, config: dict = None):

        selector = "img"
        if config and "selector" in config:
            selector = config["selector"]

        async with async_playwright() as p:

            browser = await p.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage"
                ]
            )

            context = await browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                )
            )

            page = await context.new_page()

            await page.goto(url, wait_until="networkidle", timeout=30000)

            await page.wait_for_timeout(3000)

            urls = []

            for img in await page.locator(selector).all():
                src = await img.get_attribute("src")
                if not src:
                    src = await img.get_attribute("data-src")
                if src and (
                    src.endswith(".webp")
                    or src.endswith(".jpg")
                    or src.endswith(".png")
                ):
                    try:
                        dims = await img.evaluate(
                            "el => ({w: el.naturalWidth, h: el.naturalHeight})"
                        )
                        w = int(dims.get("w", 0))
                        h = int(dims.get("h", 0))
                        # Keep all content-sized images (filter only tiny icons)
                        if w > 200 and h > 100:
                            urls.append(src)
                            print(f"  [asura] Included: {src} ({w}x{h})")
                        else:
                            print(f"  [asura] Skipped small: {src} ({w}x{h})")
                    except Exception:
                        pass

            await browser.close()

        return urls
