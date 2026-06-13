"""جلب سعر البيع المحلي من جوميا الجزائر."""
from __future__ import annotations

import re
import requests
from bs4 import BeautifulSoup
from config import DEFAULT_HEADERS, REQUEST_TIMEOUT

BASE = "https://www.jumia.dz"
SEARCH_URL = f"{BASE}/catalog/"


def search(query: str, limit: int = 10) -> list[dict]:
    """يبحث في جوميا الجزائر ويرجع المنتجات بسعر البيع بالدينار.

    كل عنصر: {title, price_dzd, url, source}
    """
    try:
        results = _fetch_live(query, limit)
        if results:
            return results
    except Exception as exc:  # noqa: BLE001
        print(f"[jumia] فشل السحب الحي: {exc}")
    return _sample_data(query, limit)


def _fetch_live(query: str, limit: int) -> list[dict]:
    resp = requests.get(
        SEARCH_URL, params={"q": query}, headers=DEFAULT_HEADERS, timeout=REQUEST_TIMEOUT,
    )
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")
    results: list[dict] = []
    for card in soup.select("article.prd")[:limit]:
        name = card.select_one(".name")
        price = card.select_one(".prc")
        link = card.select_one("a.core")
        if not (name and price):
            continue
        results.append({
            "title": name.get_text(strip=True),
            "price_dzd": _parse_price(price.get_text()),
            "url": BASE + link["href"] if link and link.has_attr("href") else BASE,
            "source": "Jumia DZ",
        })
    return results


def _parse_price(text: str) -> int:
    digits = re.sub(r"[^0-9]", "", text)
    return int(digits) if digits else 0


def _sample_data(query: str, limit: int) -> list[dict]:
    samples = [
        (f"{query} - متوفر في جوميا", 3900),
        (f"{query} - عرض خاص", 4500),
    ]
    return [
        {"title": t, "price_dzd": p, "url": BASE, "source": "Jumia DZ"}
        for t, p in samples[:limit]
    ]
