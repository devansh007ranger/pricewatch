"""Fetch product pages with polite delays, retries and a robots.txt check."""
import logging
import time
from datetime import datetime
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

log = logging.getLogger(__name__)

USER_AGENT = "PriceWatchBot/1.0 (student project)"
HEADERS = {"User-Agent": USER_AGENT}


def allowed_by_robots(url, user_agent=USER_AGENT):
    """Return True if robots.txt allows fetching the URL (True if unreachable)."""
    parts = urlparse(url)
    parser = RobotFileParser()
    parser.set_url(f"{parts.scheme}://{parts.netloc}/robots.txt")
    try:
        parser.read()
    except Exception:
        return True
    return parser.can_fetch(user_agent, url)


def fetch_html(url, retries=3, backoff=2.0, timeout=15):
    """GET a page, retrying with exponential backoff. Returns HTML or None."""
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=timeout)
            resp.raise_for_status()
            return resp.text
        except requests.RequestException as exc:
            log.warning("Attempt %d/%d failed for %s: %s", attempt, retries, url, exc)
            if attempt < retries:
                time.sleep(backoff ** attempt)
    return None


def parse_price_text(html, selector):
    """Return the raw text inside the CSS selector, or None if not found."""
    soup = BeautifulSoup(html, "html.parser")
    node = soup.select_one(selector)
    return node.get_text(strip=True) if node else None


def scrape_product(product, retries=3):
    """Scrape one product dict: {name, url, selector, target}."""
    url = product["url"]
    if not allowed_by_robots(url):
        log.warning("Skipping %s: disallowed by robots.txt", url)
        return None
    html = fetch_html(url, retries=retries)
    if html is None:
        return None
    raw = parse_price_text(html, product["selector"])
    if raw is None:
        log.warning("Price selector %r not found on %s", product["selector"], url)
        return None
    return {
        "name": product["name"],
        "url": url,
        "price_raw": raw,
        "target": product.get("target"),
        "scraped_at": datetime.now().isoformat(timespec="seconds"),
    }


def scrape_all(products, delay=2.0, retries=3):
    """Scrape every product, sleeping `delay` seconds between requests."""
    records = []
    for i, product in enumerate(products):
        if i:
            time.sleep(delay)  # throttle
        record = scrape_product(product, retries=retries)
        if record:
            records.append(record)
    return records
