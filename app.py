# -*- coding: utf-8 -*-
import gradio as gr
from forecast_engine import analyze_sales

# =========================================================
# 1. تنسيق CSS مخصص لواجهة عربية داكنة فاخرة (Glassmorphism + RTL)
# =========================================================
CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');

/* ضبط الخط والاتجاه العربي والخلفية الليلية الفاخرة */
.gradio-container {
    direction: rtl !important;
    text-align: right !important;
    font-family: 'Cairo', 'Segoe UI', Tahoma, sans-serif !important;
    background: radial-gradient(circle at top right, #111c33 0%, #070b14 55%, #050811 100%) !important;
    color: #f1f5f9 !important;
    max-width: 1380px !important;
    margin: auto !important;
}

/* تنسيق بطاقات Gradio الداخلية بلمسة زجاجية وحدود ناعمة */
.gr-panel, .gr-box, .block {
    background: rgba(15, 23, 42, 0.78) !important;
    border: 1px solid rgba(148, 163, 184, 0.16) !important;
    border-radius: 16px !important;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.35) !important;
}

/* زر التشغيل الرئيسي الذهبي المتدرج */
button.primary {
    background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%) !important;
    color: #0b1120 !important;
    font-weight: 800 !important;
    font-size: 16px !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 14px 24px !important;
    box-shadow: 0 6px 20px rgba(245, 158, 11, 0.35) !important;
    transition: all 0.25s ease !important;
}
button.primary:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 10px 26px rgba(245, 158, 11, 0.5) !important;
}

/* الأزرار الثانوية */
button.secondary {
    background: rgba(30, 41, 59, 0.9) !important;
    color: #e2e8f0 !important;
    border: 1px solid rgba(56, 189, 248, 0.35) !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    transition: all 0.25s ease !important;
}
button.secondary:hover {
    background: rgba(56, 189, 248, 0.15) !important;
    border-color: #38bdf8 !important;
}

/* تنسيق التبويبات (Tabs) */
.tab-nav {
    border-bottom: 1px solid rgba(148, 163, 184, 0.2) !important;
    gap: 8px !important;
}
.tab-nav button {
    font-weight: 700 !important;
    font-size: 14px !important;
    color: #94a3b8 !important;
    border-radius: 10px 10px 0 0 !important;
    padding: 10px 18px !important;
}
.tab-nav button.selected {
    color: #fbbf24 !important;
    background: rgba(245, 158, 11, 0.1) !important;
    border-bottom: 3px solid #f59e0b !important;
}

/* عناوين المكونات */
label span {
    color: #cbd5e1 !important;
    font-weight: 700 !important;
}

/* إخفاء تذييل Gradio الافتراضي لإظهار الواجهة كمنتج تجاري مستقل */
footer {
    display: none !important;
}
"""

# =========================================================
# 2. بانر الرأس الفاخر (Hero Header)
# =========================================================
HERO_HEADER_HTML = """
<div style="
    background: linear-gradient(135deg, rgba(15, 23, 42, 0.95) 0%, rgba(30, 41, 59, 0.85) 50%, rgba(17, 24, 39, 0.95) 100%);
    border: 1px solid rgba(245, 158, 11, 0.35);
    border-radius: 20px;
    padding: 28px 32px;
    margin-bottom: 12px;
    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.45);
    position: relative;
    overflow: hidden;
">
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:14px;">
        <div>
            <span style="
                display:inline-block;
                background: rgba(245, 158, 11, 0.15);
                color: #fbbf24;
                border: 1px solid rgba(245, 158, 11, 0.4);
                padding: 4px 14px;
                border-radius: 999px;
                font-size: 12px;
                font-weight: 700;
                margin-bottom: 10px;
            ">✨ AI Business Intelligence • الإصدار التنفيذي</span>
            <h1 style="margin:0; font-size:30px; font-weight:800; color:#ffffff; letter-spacing:-0.5px;">
                📊 محلل المبيعات الذكي والتنبؤ المستقبلي
            </h1>
            <p style="margin:8px 0 0 0; font-size:15px; color:#94a3b8; max-width:750px;">
                منصة ذكاء اصطناعي لتحليل حركة المخزون والمبيعات (أسبوع / أسبوعين / شهر)، والتنبؤ بالطلب المستقبلي عبر الانحدار الخطي، وإصدار تقارير شراء فورية للإدارة.
            </p>
        </div>
        <div style="
            background: rgba(6, 182, 212, 0.1);
            border: 1px solid rgba(6, 182, 212, 0.3);
            border-radius: 14px;
            padding: 12px 18px;
            text-align: center;
        ">
            <div style="font-size:12px; color:#67e8f9; font-weight:700;">محرك التنبؤ النشط</div>
            <div style="font-size:16px; color:#ffffff; font-weight:800; margin-top:4px;">Linear Regression AI</div>
        </div>
    </div>
</div>
"""

# =========================================================
# 3. شاشة البطاقات الافتراضية قبل التشغيل
# =========================================================
INITIAL_KPI_HTML = """
<div style="
    background: rgba(15, 23, 42, 0.65);
    border: 1px dashed rgba(148, 163, 184, 0.35);
    border-radius: 16px;
    padding: 26px;
    text-align: center;
    color: #94a3b8;
    font-size: 15px;
">
    🚀 اضغط على <b style="color:#fbbf24;">زر التجربة الفورية</b> بالأعلى أو ارفع ملف مبيعات شركتك لعرض بطاقات المؤشرات التنفيذية والتنبؤات والرسومات البيانية.
</div>
"""


# =========================================================
# 4. دالة توليد 4 بطاقات KPI فاخرة من نتائج المحرك
# =========================================================
def build_kpi_cards(report_df):
    total_products = len(report_df)
    total_rev = int(report_df["إجمالي_الإيراد_المالي"].sum())
    urgent_count = int((report_df["العجز_للأسبوع_القادم"] > 0).sum())
    top_m = report_df.loc[report_df["مباع_الشهر"].idxmax()]
    low_m = report_df.loc[report_df["مباع_الشهر"].idxmin()]

    top_name = f"{top_m['المنتج']} ({top_m['الرمز']})"
    low_name = f"{low_m['المنتج']} ({low_m['الرمز']})"

    urgent_border = "#ef4444" if urgent_count > 0 else "#10b981"
    urgent_bg = "rgba(239, 68, 68, 0.12)" if urgent_count > 0 else "rgba(16, 185, 129, 0.12)"
    urgent_text = "#fca5a5" if urgent_count > 0 else "#6ee7b7"

    return f"""
    <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap:16px; margin: 6px 0 10px 0;">
        
        <div style="background:linear-gradient(145deg, #0f172a, #1e293b); border:1px solid rgba(245, 158, 11, 0.4); border-radius:16px; padding:18px 20px; box-shadow:0 8px 24px rgba(0,0,0,0.3);">
            <div style="font-size:13px; color:#fbbf24; font-weight:700;">💰 إجمالي الإيرادات الشهرية</div>
            <div style="font-size:26px; font-weight:800; color:#ffffff; margin-top:8px;">{total_rev:,}</div>
            <div style="font-size:12px; color:#94a3b8; margin-top:4px;">لعدد {total_products} منتجاً محللاً</div>
        </div>

        <div style="background:{urgent_bg}; border:1px solid {urgent_border}; border-radius:16px; padding:18px 20px; box-shadow:0 8px 24px rgba(0,0,0,0.3);">
            <div style="font-size:13px; color:{urgent_text}; font-weight:700;">🚨 أصناف مهددة بالعجز (7 أيام)</div>
            <div style="font-size:26px; font-weight:800; color:#ffffff; margin-top:8px;">{urgent_count} منتجات</div>
            <div style="font-size:12px; color:#cbd5e1; margin-top:4px;">تتطلب إعادة طلب عاجل</div>
        </div>

        <div style="background:linear-gradient(145deg, #0f172a, #132a2e); border:1px solid rgba(16, 185, 129, 0.4); border-radius:16px; padding:18px 20px; box-shadow:0 8px 24px rgba(0,0,0,0.3);">
            <div style="font-size:13px; color:#34d399; font-weight:700;">🏆 الأكثر طلباً خلال الشهر</div>
            <div style="font-size:18px; font-weight:800; color:#ffffff; margin-top:10px;">{top_name}</div>
            <div style="font-size:12px; color:#94a3b8; margin-top:6px;">المباع: {int(top_m['مباع_الشهر'])} وحدة</div>
        </div>

        <div style="background:linear-gradient(145deg, #0f172a, #1e1b33); border:1px solid rgba(139, 92, 246, 0.4); border-radius:16px; padding:18px 20px; box-shadow:0 8px 24px rgba(0,0,0,0.3);">
            <div style="font-size:13px; color:#c4b5fd; font-weight:700;">📉 الأقل طلباً خلال الشهر</div>
            <div style="font-size:18px; font-weight:800; color:#ffffff; margin-top:10px;">{low_name}</div>
            <div style="font-size:12px; color:#94a3b8; margin-top:6px;">المباع: {int(low_m['مباع_الشهر'])} وحدة</div>
        </div>

    </div>
    """


def build_error_banner(message):
    return f"""
    <div style="background:rgba(239, 68, 68, 0.15); border:1px solid #ef4444; color:#fecaca; padding:16px 20px; border-radius:14px; font-weight:700;">
        ⚠️ {message}
    </div>
    """


# =========================================================
# 5. دوال التشغيل وربط المحرك بالواجهة
# =========================================================
def run_analysis(file_path):
    try:
        summary, rankings_df, report_df, chart1, chart2, chart3, report_path = analyze_sales(file_path)
        kpi_html = build_kpi_cards(report_df)
        return kpi_html, rankings_df, report_df, chart1, chart2, chart3, report_path
    except Exception as e:
        return build_error_banner(f"حدث خطأ أثناء تحليل الملف: {e}"), None, None, None, None, None, None


def run_sample():
    return run_analysis("data/sample_sales.csv")


def run_uploaded(file):
    if file is None:
        return build_error_banner("يرجى رفع ملف مبيعات بصيغة CSV أو Excel أولاً."), None, None, None, None, None, None
    return run_analysis(file.name)


# =========================================================
# 6. بناء الواجهة التفاعلية الكاملة
# =========================================================
theme = gr.themes.Soft(
    primary_hue="amber",
    secondary_hue="cyan",
    neutral_hue="slate",
)

with gr.Blocks(title="Smart Sales Forecaster | لوحة المبيعات الذكية", theme=theme, css=CUSTOM_CSS) as demo:
    # الرأس التنفيذي الفاخر
    gr.HTML(HERO_HEADER_HTML)

    # شريط التحكم ورفع الملفات
    with gr.Row(equal_height=True):
        with gr.Column(scale=2):
            sample_btn = gr.Button("🚀 تشغيل التحليل الفوري (بيانات 11 منتجاً لمدة شهر)", variant="primary")
            analyze_btn = gr.Button("🔍 تحليل ملف الشركة المرفوع والتنبؤ بالنواقص", variant="secondary")
        with gr.Column(scale=3):
            file_input = gr.File(
                label="📂 ارفع ملف مبيعات شركتك (CSV أو Excel)",
                file_types=[".csv", ".xlsx", ".xls"],
                height=110
            )
        with gr.Column(scale=2):
            report_out = gr.File(
                label="📥 تحميل تقرير Excel الشامل (3 أوراق عمل)",
                height=110
            )

    # منطقة بطاقات المؤشرات التنفيذية (KPI Cards)
    kpi_out = gr.HTML(value=INITIAL_KPI_HTML)

    # تنظيم الرسومات والجداول داخل تبويبات نظيفة واحترافية
    with gr.Tabs():
        with gr.Tab("📈 الرسومات البيانية التفاعلية"):
            with gr.Tabs():
                with gr.Tab("⚖️ المخزون مقابل التنبؤ (الـ 11 منتجاً)"):
                    chart1_out = gr.Image(label="المخزون المتبقي الحالي مقابل الطلب المتوقع للأسبوع القادم", show_download_button=True)
                with gr.Tab("📊 مبيعات الأسبوع والأسبوعين والشهر"):
                    chart2_out = gr.Image(label="مقارنة حجم المبيعات عبر الفترات الزمنية", show_download_button=True)
                with gr.Tab("🚨 مخطط العجز والفائض (أولويات الشراء)"):
                    chart3_out = gr.Image(label="الأحمر = عجز عاجل | الأخضر = فائض آمن", show_download_button=True)

        with gr.Tab("🏆 الأكثر والأقل طلباً (الالتقاء بالوسط)"):
            rankings_out = gr.Dataframe(
                label="ترتيب المنتجات من الأكثر نزولاً ومن الأقل صعوداً حتى نقطة الوسط (أسبوع / أسبوعين / شهر)",
                wrap=True
            )

        with gr.Tab("📋 الجدول الشامل للمخزون والتنبؤ"):
            table_out = gr.Dataframe(
                label="تفاصيل كل منتج: السعر، تاريخ الطلب، الإجمالي قبل البيع، المباع والمتبقي، التنبؤ، العجز، والتوصية",
                wrap=True
            )

    # تذييل احترافي مخصص باسمك
    gr.HTML("""
    <div style="text-align:center; padding:18px 0 6px 0; color:#64748b; font-size:13px;">
        تم التطوير بواسطة <b style="color:#fbbf24;">حميد العذيب (Hamed Al-Otheeb)</b> • Smart Sales Forecaster AI © 2026
    </div>
    """)

    # ربط الأزرار بالمخرجات
    outputs_list = [kpi_out, rankings_out, table_out, chart1_out, chart2_out, chart3_out, report_out]
    sample_btn.click(fn=run_sample, outputs=outputs_list)
    analyze_btn.click(fn=run_uploaded, inputs=[file_input], outputs=outputs_list)

if __name__ == "__main__":
    demo.launch()