"""المنتجات والإعلانات الرائجة على تيك توك (Creative Center).

صفحة Creative Center عامة ومجانية. تتغيّر بنيتها أحيانًا، لذا
الوحدة معيارية مع بيانات تجريبية احتياطية.
"""
from __future__ import annotations

import requests
from config import DEFAULT_HEADERS, REQUEST_TIMEOUT

TRENDS_URL = (
    "https://ads.tiktok.com/creative_radar_api/v1/popular_trend/product/list"
)


def trending(limit: int = 10) -> list[dict]:
    """يرجع قائمة المنتجات الرائجة على تيك توك.

    كل عنصر: {title, category, popularity}
    """
    try:
        results = _fetch_live(limit)
        if results:
            return results
    except Exception as exc:  # noqa: BLE001
        print(f"[tiktok] فشل السحب الحي: {exc}")
    return _sample_data(limit)


def _fetch_live(limit: int) -> list[dict]:
    params = {"page": 1, "limit": limit, "period": 7, "region": "DZ"}
    resp = requests.get(
        TRENDS_URL, params=params, headers=DEFAULT_HEADERS, timeout=REQUEST_TIMEOUT
    )
    resp.raise_for_status()
    items = resp.json().get("data", {}).get("list", []) or []
    return [
        {
            "title": it.get("name", ""),
            "category": it.get("category", ""),
            "popularity": it.get("popularity", 0),
        }
        for it in items[:limit]
    ]


def _sample_data(limit: int) -> list[dict]:
    samples = [
        ("ساعة ذكية رياضية", "إلكترونيات", 95),
        ("منظّم أدوات المطبخ", "منزل", 88),
        ("مصباح LED للسيارة", "سيارات", 82),
        ("حقيبة ظهر مقاومة للماء", "إكسسوارات", 79),
        ("جهاز تدليك الرقبة", "صحة", 75),
    ]
    return [
        {"title": t, "category": c, "popularity": p}
        for t, c, p in samples[:limit]
    ]
