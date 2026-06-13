"""جلب سعر الشراء (التكلفة) وعدد الطلبات من علي إكسبريس.

ملاحظة: علي إكسبريس يغيّر بنية صفحاته كثيرًا ويستخدم حماية ضد البوتات.
هذه الوحدة معيارية: إن فشل السحب الحي تُرجع بيانات تجريبية واضحة
لكي تستمر بقية الواجهة في العمل. عدّل دالة _parse عند تغيّر الموقع.
"""
from __future__ import annotations

import re
import requests
from config import DEFAULT_HEADERS, REQUEST_TIMEOUT, USD_TO_DZD

SEARCH_URL = "https://www.aliexpress.com/wholesale"


def search(query: str, limit: int = 10) -> list[dict]:
    """يبحث عن منتج ويرجع قائمة نتائج بالسعر وعدد الطلبات.

    كل عنصر: {title, cost_usd, cost_dzd, orders, url}
    """
    try:
        results = _fetch_live(query, limit)
        if results:
            return results
    except Exception as exc:  # noqa: BLE001
        print(f"[aliexpress] فشل السحب الحي: {exc}")
    return _sample_data(query, limit)


def _fetch_live(query: str, limit: int) -> list[dict]:
    params = {"SearchText": query}
    resp = requests.get(
        SEARCH_URL, params=params, headers=DEFAULT_HEADERS, timeout=REQUEST_TIMEOUT
    )
    resp.raise_for_status()
    return _parse(resp.text, limit)


def _parse(html: str, limit: int) -> list[dict]:
    """يستخرج البيانات من بيانات JSON المضمّنة في الصفحة."""
    results: list[dict] = []
    blocks = re.findall(r'"productId":"?(\d+)"?.*?"title":"([^"]+)".*?"formatTradeCount":"([^"]*)"', html)
    for pid, title, trade in blocks[:limit]:
        price_match = re.search(r'\$([0-9]+\.?[0-9]*)', html)
        cost_usd = float(price_match.group(1)) if price_match else 0.0
        results.append(_make_item(title, cost_usd, _parse_orders(trade), pid))
    return results


def _parse_orders(text: str) -> int:
    """يحوّل نص مثل '1,234 sold' أو '2000+' إلى رقم."""
    if not text:
        return 0
    digits = re.sub(r"[^0-9]", "", text)
    return int(digits) if digits else 0


def _make_item(title: str, cost_usd: float, orders: int, pid: str) -> dict:
    return {
        "title": title.strip(),
        "cost_usd": round(cost_usd, 2),
        "cost_dzd": round(cost_usd * USD_TO_DZD),
        "orders": orders,
        "url": f"https://www.aliexpress.com/item/{pid}.html",
    }


def _sample_data(query: str, limit: int) -> list[dict]:
    """بيانات تجريبية عند تعذّر السحب الحي."""
    samples = [
        (f"{query} - نموذج A", 3.50, 5400),
        (f"{query} - نموذج B", 5.20, 2100),
        (f"{query} - نموذج C", 8.90, 870),
    ]
    return [_make_item(t, c, o, "0000") for t, c, o in samples[:limit]]
