"""مكتبة إعلانات فيسبوك (Ad Library API) مفلترة على الجزائر.

الـ API رسمي ومجاني لكنه يتطلب توكن وصول. وثائق:
https://www.facebook.com/ads/library/api/
"""
from __future__ import annotations

import requests
from config import FB_ACCESS_TOKEN, COUNTRY_CODE, REQUEST_TIMEOUT

API_URL = "https://graph.facebook.com/v21.0/ads_archive"


def search(query: str, limit: int = 15) -> list[dict]:
    """يرجع الإعلانات النشطة في الجزائر المتعلقة بكلمة البحث.

    كل عنصر: {page_name, body, url, started}
    """
    if not FB_ACCESS_TOKEN:
        return _no_token_notice()
    try:
        return _fetch_live(query, limit)
    except Exception as exc:  # noqa: BLE001
        print(f"[facebook_ads] فشل الطلب: {exc}")
        return _no_token_notice()


def _fetch_live(query: str, limit: int) -> list[dict]:
    params = {
        "access_token": FB_ACCESS_TOKEN,
        "search_terms": query,
        "ad_reached_countries": f"['{COUNTRY_CODE}']",
        "ad_active_status": "ACTIVE",
        "fields": "page_name,ad_creative_bodies,ad_snapshot_url,ad_delivery_start_time",
        "limit": limit,
    }
    resp = requests.get(API_URL, params=params, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    data = resp.json().get("data", [])
    results: list[dict] = []
    for ad in data:
        bodies = ad.get("ad_creative_bodies") or [""]
        results.append({
            "page_name": ad.get("page_name", "غير معروف"),
            "body": bodies[0][:200],
            "url": ad.get("ad_snapshot_url", ""),
            "started": ad.get("ad_delivery_start_time", ""),
        })
    return results


def _no_token_notice() -> list[dict]:
    return [{
        "page_name": "⚠️ لم يتم ضبط توكن فيسبوك",
        "body": "أضف FB_ACCESS_TOKEN في ملف .env لعرض الإعلانات النشطة في الجزائر.",
        "url": "https://www.facebook.com/ads/library/",
        "started": "",
    }]
