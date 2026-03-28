import asyncio
import sys

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse

from parsers.registry import get_parser
from services.downloader import download_images
from services.stitcher import stitch_images


app = FastAPI()


@app.get("/scrape")
async def scrape(url: str = Query(...)):

    parser, site_config = get_parser(url)

    image_urls = await parser.get_pages(url, config=site_config)

    images = await download_images(image_urls)

    output_path = stitch_images(images)

    return FileResponse(output_path, media_type="image/png")
