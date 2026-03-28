import json

from parsers.madara import MadaraParser
from parsers.asura import AsuraParser


ENGINE_MAP = {
    "madara": MadaraParser,
    "asura": AsuraParser
}


with open("config/scrapers.json") as f:
    CONFIG = json.load(f)

DEFAULT_SELECTOR = ".reading-content img"


def get_site_config(url):

    hostname = url.split("/")[2].replace("www.", "")

    for site, config in CONFIG["sites"].items():

        if any(alias in hostname for alias in config["aliases"]):
            return config

    return None


def get_parser(url):
    """Return (parser_instance, site_config) for the given URL."""

    site_config = get_site_config(url)

    if not site_config:
        site_config = {"engine": "madara", "selector": DEFAULT_SELECTOR}

    engine = site_config["engine"]
    parser_cls = ENGINE_MAP.get(engine, MadaraParser)

    # Ensure selector has a default
    if "selector" not in site_config:
        site_config["selector"] = DEFAULT_SELECTOR

    return parser_cls(), site_config
