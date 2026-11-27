# -*- coding: utf-8 -*-
import os                                    # للتعامل مع المجلدات
import numpy as np                           # للعمليات الحسابية وإنشاء تسلسل الأيام
import pandas as pd                          # لقراءة البيانات وبناء الجداول وتصدير Excel
import matplotlib                            # مكتبة الرسوم البيانية
matplotlib.use("Agg")                        # تشغيل الرسم في الخلفية بدون فتح نوافذ إضافية
import matplotlib.pyplot as plt              # أداة رسم المخططات وحفظها كصور
from sklearn.linear_model import LinearRegression  # خوارزمية الانحدار الخطي للتنبؤ

os.makedirs("data", exist_ok=True)


def analyze_sales(file_path):
    """
    محرك تحليل المبيعات والمخزون والتنبؤ:
    - يحسب المبيعات والمتبقي خلال (أسبوع، أسبوعين، شهر).
    - يحدد الأكثر طلباً والأقل طلباً في كل فترة.
    - يتنبأ بالطلب المستقبلي ويحسب العجز والفائض.
    - يولّد 3 رسومات بيانية وتقرير Excel من 3 صفحات.
    """

    # 1. قراءة الملف المرفوع (Excel أو CSV)
    if str(file_path).endswith((".xlsx", ".xls")):
        df = pd.read_excel(file_path)
    else:
        df = pd.read_csv(file_path)

    df["date"] = pd.to_datetime(df["date"])
    df["revenue"] = df["quantity_sold"] * df["unit_price"]

    results = []

    # 2. تحليل كل منتج على حدة وتدريب نموذج تنبؤ خاص به
    for product, group in df.groupby("product_name"):
        daily = group.groupby("date", as_index=False).agg({
            "quantity_sold": "sum",
            "revenue": "sum",
            "unit_price": "last",
            "current_stock": "last"
        }).sort_values("date").reset_index(drop=True)

        # استخراج تاريخ الطلب والكمية الإجمالية قبل البيع (بمرونة لو تم رفع ملف خارجي)
        if "order_date" in group.columns:
            order_date_val = str(group["order_date"].iloc[0])
        else:
            order_date_val = daily["date"].iloc[0].strftime("%Y-%m-%d")

        total_sold_all = int(daily["quantity_sold"].sum())
        if "initial_stock" in group.columns:
            initial_stock = int(group["initial_stock"].iloc[0])
        else:
            initial_stock = int(daily["current_stock"].iloc[-1]) + total_sold_all

        unit_price = int(daily["unit_price"].iloc[-1])

        # 3. حساب المبيعات والمتبقي خلال (الأسبوع الأول، أول أسبوعين، والشهر كامل)
        sold_7d = int(daily.iloc[:7]["quantity_sold"].sum())
        sold_14d = int(daily.iloc[:14]["quantity_sold"].sum())
        sold_30d = int(daily.iloc[:30]["quantity_sold"].sum())

        rem_after_7d = max(0, initial_stock - sold_7d)
        rem_after_14d = max(0, initial_stock - sold_14d)
        rem_after_30d = max(0, initial_stock - sold_30d)  # المتبقي الفعلي الحالي بعد الشهر

        total_revenue = int(daily["revenue"].sum())

        # 4. تدريب نموذج الانحدار الخطي (LinearRegression) على سجل الأيام
        n_days = len(daily)
        X = np.arange(n_days).reshape(-1, 1)  # أرقام الأيام: 0, 1, 2, ..., n-1
        y = daily["quantity_sold"].values     # الكميات المباعة يومياً

        model = LinearRegression()
        model.fit(X, y)

        # التنبؤ بالطلب للأسبوع القادم (7 أيام)، الأسبوعين القادمين (14 يوماً)، والشهر القادم (30 يوماً)
        future_7 = np.arange(n_days, n_days + 7).reshape(-1, 1)
        future_14 = np.arange(n_days, n_days + 14).reshape(-1, 1)
        future_30 = np.arange(n_days, n_days + 30).reshape(-1, 1)

        pred_7d = max(0, int(round(model.predict(future_7).sum())))
        pred_14d = max(0, int(round(model.predict(future_14).sum())))
        pred_30d = max(0, int(round(model.predict(future_30).sum())))

        # 5. حساب العجز والمتوفر (الفائض) مقارنة بالمخزون المتبقي حالياً
        shortage_7d = max(0, pred_7d - rem_after_30d)
        surplus_7d = max(0, rem_after_30d - pred_7d)
        shortage_30d = max(0, pred_30d - rem_after_30d)

        # تحديد توصية النظام الإدارية بالعربي
        if shortage_7d > 0:
            status = f"⚠️ نقص عاجل! اطلب {shortage_7d} وحدة للأسبوع (و {shortage_30d} للشهر)"
        elif rem_after_30d < pred_14d:
            status = f"🟡 يكفي أسبوعاً فقط — اطلب {max(0, pred_14d - rem_after_30d)} للأسبوعين"
        else:
            status = "✅ المخزون آمن لأكثر من أسبوعين"

        results.append({
            "المنتج": product,
            "سعر_الوحدة": unit_price,
            "تاريخ_الطلب": order_date_val,
            "الإجمالي_قبل_البيع": initial_stock,
            "مباع_الأسبوع": sold_7d,
            "المتبقي_بعد_أسبوع": rem_after_7d,
            "مباع_الأسبوعين": sold_14d,
            "المتبقي_بعد_أسبوعين": rem_after_14d,
            "مباع_الشهر": sold_30d,
            "المتبقي_الحالي_بعد_الشهر": rem_after_30d,
            "إجمالي_الإيراد_المالي": total_revenue,
            "تنبؤ_الأسبوع_القادم": pred_7d,
            "تنبؤ_الأسبوعين_القادمين": pred_14d,
            "تنبؤ_الشهر_القادم": pred_30d,
            "العجز_للأسبوع_القادم": shortage_7d,
            "المتوفر_الفائض_بعد_الأسبوع": surplus_7d,
            "العجز_لتغطية_الشهر": shortage_30d,
            "توصية_النظام": status,
        })

    # 6. ترتيب الجدول الشامل من الأكثر عجزاً إلى الأقل وإضافة رمز مرجعي للرسومات (P1..P11)
    report_df = pd.DataFrame(results).sort_values("العجز_للأسبوع_القادم", ascending=False).reset_index(drop=True)
    report_df.insert(0, "الرمز", [f"P{i + 1}" for i in range(len(report_df))])

    # 7. بناء جدول الترتيب المتقابل (الأكثر طلباً نزولاً + الأقل طلباً صعوداً حتى الالتقاء في الوسط)
    def build_meet_in_middle(col_name, period_label):
        # ترتيب كل المنتجات من الأعلى مبيعاً إلى الأقل مبيعاً في الفترة المحددة
        sorted_df = report_df.sort_values(col_name, ascending=False).reset_index(drop=True)
        n = len(sorted_df)   # إجمالي عدد المنتجات (مثلاً 11)
        half = n // 2        # عدد الخطوات من كل طرف قبل الوصول للوسط (11 // 2 = 5)

        rows = []
        # التحرك بمؤشرين متقابلين: i من البداية (الأعلى)، و (n - 1 - i) من النهاية (الأقل)
        for i in range(half):
            top_row = sorted_df.iloc[i]            # الأكثر طلباً (1، 2، 3، 4، 5)
            low_row = sorted_df.iloc[n - 1 - i]    # الأقل طلباً (11، 10، 9، 8، 7)

            rows.append({
                "الفترة": period_label,
                "المرتبة": f"المرتبة {i + 1}",
                "الأكثر_طلباً_(نزولاً_للوسط)": f"{top_row['المنتج']} ({top_row['الرمز']})",
                "كمية_الأكثر": int(top_row[col_name]),
                "الأقل_طلباً_(صعوداً_للوسط)": f"{low_row['المنتج']} ({low_row['الرمز']})",
                "كمية_الأقل": int(low_row[col_name]),
            })

        # إذا كان عدد المنتجات فردياً (مثل 11)، نعرض المنتج الأوسط (رقم 6) كنقطة التقاء ويتوقف الترتيب
        if n % 2 == 1:
            mid_row = sorted_df.iloc[half]
            rows.append({
                "الفترة": period_label,
                "المرتبة": "📍 نقطة الالتقاء (الوسط)",
                "الأكثر_طلباً_(نزولاً_للوسط)": f"{mid_row['المنتج']} ({mid_row['الرمز']})",
                "كمية_الأكثر": int(mid_row[col_name]),
                "الأقل_طلباً_(صعوداً_للوسط)": f"{mid_row['المنتج']} ({mid_row['الرمز']})",
                "كمية_الأقل": int(mid_row[col_name]),
            })

        return rows

    # تجميع الترتيب للفترات الثلاث (الأسبوع، الأسبوعين، الشهر) في جدول واحد منظم
    ranking_rows = (
        build_meet_in_middle("مباع_الأسبوع", "الأسبوع الأول (7 أيام)")
        + build_meet_in_middle("مباع_الأسبوعين", "الأسبوعين (14 يوماً)")
        + build_meet_in_middle("مباع_الشهر", "الشهر كامل (30 يوماً)")
    )
    rankings_df = pd.DataFrame(ranking_rows)

    # جدول أصناف العجز العاجل فقط
    urgent_df = report_df[report_df["العجز_للأسبوع_القادم"] > 0][[
        "الرمز", "المنتج", "المتبقي_الحالي_بعد_الشهر", "تنبؤ_الأسبوع_القادم",
        "العجز_للأسبوع_القادم", "العجز_لتغطية_الشهر", "توصية_النظام"
    ]]

    # 8. حفظ تقرير Excel احترافي من 3 صفحات منفصلة (.xlsx)
    report_path = "data/smart_sales_full_report.xlsx"
    with pd.ExcelWriter(report_path, engine="openpyxl") as writer:
        report_df.to_excel(writer, sheet_name="التقرير_الشامل", index=False)
        rankings_df.to_excel(writer, sheet_name="الأكثر_والأقل_طلباً", index=False)
        urgent_df.to_excel(writer, sheet_name="أولويات_الشراء", index=False)

    # ---------------------------------------------------------
    # تفعيل الثيم الداكن الفاخر للرسومات البيانية ليتناسق مع الواجهة
    plt.style.use("dark_background")
    plt.rcParams["figure.facecolor"] = "#0f172a"
    plt.rcParams["axes.facecolor"] = "#0b1120"
    plt.rcParams["axes.edgecolor"] = "#334155"
    plt.rcParams["grid.color"] = "#1e293b"
    # 9. توليد 3 رسومات بيانية تشمل جميع المنتجات (الـ 11 كاملة)
    # ---------------------------------------------------------
    codes = report_df["الرمز"].tolist()
    x = np.arange(len(codes))

    # الرسم الأول: مقارنة المخزون المتبقي الحالي مقابل الطلب المتوقع للأسبوع القادم
    chart1_path = "data/chart_stock_vs_forecast.png"
    w = 0.38
    plt.figure(figsize=(12, 5.5))
    b1 = plt.bar(x - w / 2, report_df["المتبقي_الحالي_بعد_الشهر"], w, label="Current Remaining Stock", color="#2980b9")
    b2 = plt.bar(x + w / 2, report_df["تنبؤ_الأسبوع_القادم"], w, label="Predicted 7-Day Demand", color="#e67e22")
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2, h + 2, f"{int(h)}", ha="center", va="bottom", fontsize=8)
    plt.xticks(x, codes)
    plt.ylabel("Quantity")
    plt.title(f"1) Current Stock vs Predicted 7-Day Demand (All {len(codes)} Products)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(chart1_path, dpi=120)
    plt.close()

    # الرسم الثاني: مقارنة المبيعات خلال (أسبوع / أسبوعين / شهر) لتوضيح الأكثر والأقل طلباً
    chart2_path = "data/chart_sales_periods.png"
    w3 = 0.26
    plt.figure(figsize=(12, 5.5))
    plt.bar(x - w3, report_df["مباع_الأسبوع"], w3, label="Week 1 Sales (7d)", color="#1abc9c")
    plt.bar(x, report_df["مباع_الأسبوعين"], w3, label="2 Weeks Sales (14d)", color="#3498db")
    plt.bar(x + w3, report_df["مباع_الشهر"], w3, label="Month Sales (30d)", color="#9b59b6")
    plt.xticks(x, codes)
    plt.ylabel("Units Sold")
    plt.title(f"2) Sales Comparison: Week vs 2 Weeks vs Month (All {len(codes)} Products)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(chart2_path, dpi=120)
    plt.close()

    # الرسم الثالث: مخطط العجز والفائض المتوقع للأسبوع القادم (أحمر للعجز، أخضر للمتوفر)
    chart3_path = "data/chart_shortage_surplus.png"
    net_balance = report_df["المتبقي_الحالي_بعد_الشهر"] - report_df["تنبؤ_الأسبوع_القادم"]
    colors = ["#e74c3c" if val < 0 else "#27ae60" for val in net_balance]
    plt.figure(figsize=(12, 5.5))
    bars3 = plt.bar(x, net_balance, color=colors)
    color="#94a3b8"
    for bar, val in zip(bars3, net_balance):
        offset = 3 if val >= 0 else -10
        plt.text(bar.get_x() + bar.get_width() / 2, val + offset, f"{int(val)}", ha="center", fontsize=9, fontweight="bold")
    plt.xticks(x, codes)
    plt.ylabel("Surplus (+) / Shortage (-)")
    plt.title(f"3) Next 7-Day Net Balance: Red = Shortage | Green = Safe Surplus (All {len(codes)} Products)")
    plt.tight_layout()
    plt.savefig(chart3_path, dpi=120)
    plt.close()

    # 10. صياغة الملخص التنفيذي الكامل للمدير
    total_rev = int(report_df["إجمالي_الإيراد_المالي"].sum())
    urgent_count = len(urgent_df)

    # استخراج المنتج رقم 1 والأخير خلال الشهر مباشرة من الجدول الشامل للملخص السريع
    top_m = report_df.loc[report_df["مباع_الشهر"].idxmax()]
    low_m = report_df.loc[report_df["مباع_الشهر"].idxmin()]
    top_month = f"{top_m['المنتج']} ({top_m['الرمز']})"
    low_month = f"{low_m['المنتج']} ({low_m['الرمز']})"

    summary = (
        f"عدد المنتجات المحللة: {len(report_df)} منتجاً | إجمالي الإيرادات الشهرية: {total_rev:,}\n"
        f"الأكثر طلباً خلال الشهر: {top_month} | الأقل طلباً خلال الشهر: {low_month}\n"
        f"عدد المنتجات المهددة بالعجز خلال الأسبوع القادم: {urgent_count} منتجات (راجع تبويب أولويات الشراء في ملف Excel)"
    )

    return summary, rankings_df, report_df, chart1_path, chart2_path, chart3_path, report_path