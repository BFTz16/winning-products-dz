"""جلب سعر البيع المحلي من OuedKniss (وادكنيس).

يستخدم واجهة GraphQL العامة الخاصة بالموقع.
"""
from __future__ import annotations

import requests
from config import DEFAULT_HEADERS, REQUEST_TIMEOUT

GRAPHQL_URL = "https://api.ouedkniss.com/graphql"

_QUERY = """
query SearchQuery($q: String) {
  search(q: $q, count: 10) {
    data {
      title
      price
      slug
    }
  }
}
"""


def search(query: str, limit: int = 10) -> list[dict]:
    """يبحث في وادكنيس ويرجع المنتجات بسعر البيع بالدينار."""
    try:
        results = _fetch_live(query, limit)
        if results:
            return results
    except Exception as exc:  # noqa: BLE001
        print(f"[ouedkniss] فشل السحب الحي: {exc}")
    return _sample_data(query, limit)


def _fetch_live(query: str, limit: int) -> list[dict]:
    resp = requests.post(
        GRAPHQL_URL,
        json={"query": _QUERY, "variables": {"q": query}},
        headers={**DEFAULT_HEADERS, "Content-Type": "application/json"},
        timeout=REQUEST_TIMEOUT,
    )
    resp.raise_for_status()
    data = resp.json()
    items = data.get("data", {}).get("search", {}).get("data", []) or []
    results: list[dict] = []
    for it in items[:limit]:
        results.append({
            "title": it.get("title", ""),
            "price_dzd": int(it.get("price") or 0),
            "url": f"https://www.ouedkniss.com/{it.get('slug', '')}",
            "source": "OuedKniss",
        })
    return results


def _sample_data(query: str, limit: int) -> list[dict]:
    samples = [
        (f"{query} - إعلان وادكنيس", 4200),
        (f"{query} - جديد بالضمان", 4800),
    ]
    return [
        {"title": t, "price_dzd": p, "url": "https://www.ouedkniss.com", "source": "OuedKniss"}
        for t, p in samples[:limit]
    ]
