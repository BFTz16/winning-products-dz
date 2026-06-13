"""إعدادات التطبيق العامة."""
import os
from dotenv import load_dotenv

load_dotenv()

# سعر الصرف الافتراضي (قابل للتعديل من الواجهة أو ملف .env)
USD_TO_DZD = float(os.getenv("USD_TO_DZD", "255"))

# توكن مكتبة إعلانات فيسبوك
FB_ACCESS_TOKEN = os.getenv("FB_ACCESS_TOKEN", "")

# رمز الدولة: الجزائر
COUNTRY_CODE = "DZ"

# ترويسة المتصفح لتجنب الحظر عند سحب البيانات
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ar,fr;q=0.8,en;q=0.6",
}

# مهلة الطلبات بالثواني
REQUEST_TIMEOUT = 15
