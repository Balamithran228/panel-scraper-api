# Panel Scraper API - Implementation Guide

This guide explains the complete architecture and implementation of the Panel Scraper API from scratch. 

## Overview
The Panel Scraper API is a FastAPI-based web service that takes a URL of a manga/comic chapter, automatically determines how to extract the images from that specific website, downloads them in the correct order, and stitches them vertically into a single perfectly aligned image file.

It's designed to be **modular**, meaning you can easily add support for new manga websites without changing the core application logic.

## Project Structure

```text
panel-scraper-api/
├── main.py                 # The FastAPI application and main endpoint
├── run.py                  # Script to start the server (Uvicorn)
├── config/
│   └── scrapers.json       # Configuration file linking websites to their scrapers
├── parsers/
│   ├── base.py             # Base blueprint for all scrapers
│   ├── registry.py         # The "Router" that matches a URL to the right scraper
│   ├── asura.py            # Dynamic scraper (uses Playwright for JS-heavy sites)
│   └── madara.py           # Static scraper (uses Requests+BS4 for simple HTML sites)
└── services/
    ├── downloader.py       # Downloads the images safely
    └── stitcher.py         # Merges all images into one long vertical image
```

---

## 1. The Core Flow (`main.py`)

The application exposes a single endpoint `/scrape` that orchestrates the entire process:

1. **Get the right parser:** Looks at the URL and asks the `registry` which parser and settings to use.
2. **Extract image URLs:** The chosen parser visits the site and finds the URLs of all chapter images.
3. **Download images:** The `downloader` fetches all those images into memory.
4. **Stitch images:** The `stitcher` combines them into one long vertical PNG file.
5. **Return result:** The finished file is returned to the user.

---

## 2. Configuration (`config/scrapers.json`)

Instead of hardcoding how to scrape every single website inside python code, we use a configuration file. 

```json
"aquareader.net": {
  "aliases": ["aquareader.net"],
  "engine": "madara",
  "selector": ".reading-content img"
}
```
- **aliases**: Parts of the URL to look for to match this config.
- **engine**: Which underlying parsing logic to use (`madara` for normal HTML, `asura` for Javascript-rendered pages).
- **selector**: The CSS selector used to find the main comic images on the page.

---

## 3. The Parsers

### The Registry (`parsers/registry.py`)
Think of this as a traffic cop. When given a URL like `https://aquareader.net/...`, it:
1. Opens `scrapers.json`.
2. Finds the configuration for `aquareader.net`.
3. Sees it uses the `"madara"` engine and the `".reading-content img"` selector.
4. Returns the `MadaraParser` python class and the configuration dict back to `main.py`.

### Static Parser (`parsers/madara.py`)
Used for websites where the chapter images are loaded in plain HTML.
- It uses `httpx` to fetch the raw HTML.
- It uses `BeautifulSoup` to parse the HTML.
- It looks for images matching the `selector` provided by the config.
- It's very fast but doesn't work if images require Javascript to load.

### Dynamic Parser (`parsers/asura.py`)
Used for modern/complex websites that use Javascript frameworks (like React/Next.js) or have anti-bot protection.
- It uses `playwright` to actually open a headless chromium browser.
- It lets the page load fully, executes the Javascript, and scrolls if necessary.
- It then grabs the images based on the config.
- Slower but much more reliable for heavily protected sites.

---

## 4. The Services

### Downloader (`services/downloader.py`)
Takes a list of image URLs and downloads the actual image bytes.
**Smart features:**
- It dynamically generates the `Referer` header based on the URL being downloaded. Many manga sites will block image downloads (returning a 403 Forbidden error) if the `Referer` header doesn't match their own domain. 
- Disguises itself as a normal Chrome user via the `User-Agent` header.

### Stitcher (`services/stitcher.py`)
Takes raw image bytes, converts them to `Pillow` (PIL) Image objects, and stitches them together.
**Smart features:**
- **Auto-resizing:** Manga pages aren't always the exact same width. The stitcher finds the most common width in the chapter, and intelligently resizes any odd pages to perfectly match, preserving aspect ratios so images aren't stretched.
- **Filtering:** It automatically drops tiny images (less than 100x100 pixels), ignoring website logos or tiny UI icons that accidentally got scraped, ensuring only the comic panels remain.

---

## How to add a new website

Because of this architecture, adding a new website takes 10 seconds and requires **zero Python code changes**.

Just open `config/scrapers.json` and add a new block. 
For example, to add `new-manga-site.com` which uses standard HTML:

```json
"new-manga-site.com": {
  "aliases": ["new-manga-site.com"],
  "engine": "madara",
  "selector": "div.chapter-video-frame img"
}
```
If the site requires Javascript to load its images or has Cloudflare protection, just change `"engine": "madara"` to `"engine": "asura"`.

---

## How to run it

1. Start the server:
```bash
python run.py
```

2. Test the API by opening your browser to:
`http://localhost:8000/scrape?url=YOUR_MANGA_CHAPTER_URL`
