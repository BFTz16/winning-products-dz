"""تطبيق ويب للبحث عن المنتجات الرابحة في السوق الجزائري.

التشغيل:  streamlit run app.py
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

import config
from scrapers import aliexpress, jumia, ouedkniss, facebook_ads, tiktok

st.set_page_config(page_title="المنتجات الرابحة - الجزائر", page_icon="🛍️", layout="wide")

st.markdown(
    """
    <style>
    body, .stApp, .block-container { direction: rtl; text-align: right; }
    .stDataFrame { direction: ltr; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🛍️ المنتجات الرابحة في السوق الجزائري")
st.caption("تحليل سعر الشراء والبيع وهامش الربح + الإعلانات الرائجة على فيسبوك وتيك توك")

with st.sidebar:
    st.header("⚙️ الإعدادات")
    usd_to_dzd = st.number_input(
        "سعر صرف الدولار (DZD)", min_value=100.0, max_value=400.0,
        value=float(config.USD_TO_DZD), step=1.0,
    )
    config.USD_TO_DZD = usd_to_dzd
    shipping_dzd = st.number_input(
        "تكلفة الشحن للوحدة (DZD)", min_value=0, value=600, step=50,
    )
    ads_cost_dzd = st.number_input(
        "تكلفة الإعلان لكل طلب (DZD)", min_value=0, value=800, step=50,
    )
    st.divider()
    st.markdown("💡 عدّل سعر الصرف حسب السوق الموازي.")

query = st.text_input("🔍 ابحث عن منتج", placeholder="مثال: ساعة ذكية")

tab1, tab2, tab3 = st.tabs([
    "💰 تحليل الأسعار والربح",
    "📢 إعلانات فيسبوك (الجزائر)",
    "🎵 الرائج على تيك توك",
])

with tab1:
    if query:
        with st.spinner("جاري جلب البيانات..."):
            cost_items = aliexpress.search(query, limit=5)
            sell_items = jumia.search(query, limit=5) + ouedkniss.search(query, limit=5)

        avg_sell = (
            sum(i["price_dzd"] for i in sell_items) / len(sell_items)
            if sell_items else 0
        )

        st.subheader("📦 سعر الشراء وعدد الطلبات (علي إكسبريس)")
        rows = []
        for it in cost_items:
            total_cost = it["cost_dzd"] + shipping_dzd + ads_cost_dzd
            profit = round(avg_sell - total_cost)
            margin = round((profit / avg_sell) * 100, 1) if avg_sell else 0
            rows.append({
                "المنتج": it["title"],
                "سعر الشراء (DZD)": it["cost_dzd"],
                "عدد الطلبات": it["orders"],
                "التكلفة الإجمالية": total_cost,
                "سعر البيع المتوقع": round(avg_sell),
                "الربح المتوقع": profit,
                "الهامش %": margin,
            })
        if rows:
            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True)
            best = max(rows, key=lambda r: r["الربح المتوقع"])
            st.success(
                f"🏆 الأفضل ربحًا: **{best['المنتج']}** "
                f"بربح متوقع **{best['الربح المتوقع']} دج** "
                f"وهامش **{best['الهامش %']}%**"
            )

        st.subheader("🏬 سعر البيع في السوق المحلي")
        if sell_items:
            st.dataframe(
                pd.DataFrame([
                    {
                        "المنتج": i["title"],
                        "السعر (DZD)": i["price_dzd"],
                        "المصدر": i["source"],
                    }
                    for i in sell_items
                ]),
                use_container_width=True,
            )
    else:
        st.info("أدخل اسم منتج في الأعلى لبدء التحليل.")

with tab2:
    if query:
        with st.spinner("جاري جلب الإعلانات..."):
            ads = facebook_ads.search(query)
        for ad in ads:
            with st.container(border=True):
                st.markdown(f"**📄 {ad['page_name']}**")
                if ad["body"]:
                    st.write(ad["body"])
                if ad["started"]:
                    st.caption(f"بدأ الإعلان: {ad['started']}")
                if ad["url"]:
                    st.markdown(f"[عرض الإعلان]({ad['url']})")
    else:
        st.info("أدخل اسم منتج لعرض الإعلانات النشطة في الجزائر.")

with tab3:
    with st.spinner("جاري جلب المنتجات الرائجة..."):
        trends = tiktok.trending(limit=10)
    st.dataframe(
        pd.DataFrame([
            {
                "المنتج": t["title"],
                "الفئة": t["category"],
                "مؤشر الرواج": t["popularity"],
            }
            for t in trends
        ]),
        use_container_width=True,
    )

st.divider()
st.caption(
    "⚠️ الأرقام تقديرية. لا توجد منصة مجانية تكشف عدد المبيعات الحقيقي؛ "
    "نستخدم عدد الطلبات على علي إكسبريس كمؤشر على الطلب."
)
