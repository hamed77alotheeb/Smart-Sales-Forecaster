# -*- coding: utf-8 -*-
import os                                # للتعامل مع المجلدات
import random                            # لتوليد التذبذب الواقعي في المبيعات اليومية
from datetime import datetime, timedelta # لحساب تواريخ التوريد والأيام
import pandas as pd                      # لحفظ الجدول بصيغة CSV

# إنشاء مجلد data إذا لم يكن موجوداً
os.makedirs("data", exist_ok=True)

# تثبيت البذرة العشوائية للحصول على أرقام منطقية ومستقرة عند الاختبار
random.seed(42)

# قائمة 11 منتجاً تجريبياً: الاسم، سعر الوحدة، متوسط البيع اليومي، والكمية الإجمالية المشتراة قبل البيع
products = [
    {"name": "زيت محركات 5W30",    "price": 12000, "base_daily": 12, "initial_stock": 450},
    {"name": "بطارية 70 أمبير",    "price": 55000, "base_daily": 4,  "initial_stock": 155},
    {"name": "فلتر هواء أصلي",     "price": 4500,  "base_daily": 18, "initial_stock": 820},
    {"name": "إطار مقاس 16",       "price": 48000, "base_daily": 5,  "initial_stock": 190},
    {"name": "بواجي ليزر (طقم)",   "price": 18000, "base_daily": 9,  "initial_stock": 410},
    {"name": "ماء رديتر أخضر",     "price": 3500,  "base_daily": 16, "initial_stock": 590},
    {"name": "فحمات فرامل أمامية", "price": 22000, "base_daily": 7,  "initial_stock": 270},
    {"name": "فلتر زيت أصلي",      "price": 3000,  "base_daily": 22, "initial_stock": 950},
    {"name": "سير مكينة (حزام)",   "price": 9500,  "base_daily": 6,  "initial_stock": 320},
    {"name": "لمبات LED أمامية",   "price": 15000, "base_daily": 3,  "initial_stock": 180},
    {"name": "مضخة بنزين",         "price": 38000, "base_daily": 2,  "initial_stock": 85},
]

# تاريخ طلب/توريد البضاعة: قبل 30 يوماً من اليوم (بداية دورة الشهر)
order_date = datetime.now() - timedelta(days=30)
order_date_str = order_date.strftime("%Y-%m-%d")

# تتبع المخزون المتبقي لكل منتج يوماً بيوم حتى لا يتجاوز البيع الكمية المتوفرة
remaining_tracker = {p["name"]: p["initial_stock"] for p in products}
rows = []

# توليد حركة مبيعات يومية لمدة 30 يوماً كاملة
for day_idx in range(30):
    current_date = order_date + timedelta(days=day_idx)
    # زيادة 25% في الطلب أيام نهاية الأسبوع (الخميس=3، الجمعة=4)
    weekend_boost = 1.25 if current_date.weekday() in [3, 4] else 1.0

    for p in products:
        # نمو تدريجي بسيط في الطلب على مدار الشهر ليلتقطه نموذج الانحدار الخطي
        trend = 1 + (day_idx * 0.005)
        raw_qty = max(1, int(p["base_daily"] * weekend_boost * trend + random.randint(-2, 3)))

        # ضمان ألا تكون الكمية المباعة أكبر من المتبقي الفعلي في المخزن
        available = remaining_tracker[p["name"]]
        qty_sold = min(raw_qty, available)
        remaining_tracker[p["name"]] = available - qty_sold

        rows.append({
            "date": current_date.strftime("%Y-%m-%d"),  # تاريخ يوم البيع
            "order_date": order_date_str,               # تاريخ طلب وتوريد الكمية الأصلية
            "product_name": p["name"],                  # اسم المنتج
            "unit_price": p["price"],                   # سعر الوحدة
            "initial_stock": p["initial_stock"],        # إجمالي الكمية قبل البيع
            "quantity_sold": qty_sold,                  # الكمية المباعة في هذا اليوم
            "current_stock": remaining_tracker[p["name"]], # المتبقي بعد مبيعات هذا اليوم
        })

df = pd.DataFrame(rows)
df.to_csv("data/sample_sales.csv", index=False, encoding="utf-8-sig")
print(f"تم إنشاء بيانات المبيعات بنجاح لـ {len(products)} منتجاً! إجمالي السجلات: {len(df)}")