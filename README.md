# 📊 Smart Sales Forecaster | النظام الذكي لتحليل المبيعات وإدارة المخزون

An AI-powered Business Intelligence (BI) and sales forecasting system built with **Python, Scikit-Learn (Linear Regression), Pandas, Matplotlib, and Gradio**. It analyzes multi-period sales and inventory movement, ranks top and bottom performing products, predicts future demand, and exports executive multi-sheet Excel reports.

نظام ذكاء أعمال (BI) وذكاء اصطناعي لتحليل حركة المبيعات والمخزون عبر فترات متعددة، وترتيب الأصناف الأكثر والأقل طلباً، والتنبؤ بحجم الطلب المستقبلي تلقائياً عبر خوارزمية الانحدار الخطي، مع لوحة تحكم تنفيذية داكنة وتقارير Excel متكاملة.

## 📸 لقطات من النظام (Screenshots)
![لوحة المؤشرات والرسومات البيانية](demo_sales_1.png)
![الجداول التحليلية وترتيب الأصناف](demo_sales_2.png)

## ✨ المميزات الرئيسية (Key Features)
- **تحليل شامل متعدد الفترات:** تتبع الكمية الإجمالية قبل البيع، وتاريخ التوريد، والمباع والمتبقي عبر (الأسبوع الأول، الأسبوعين، والشهر الكامل).
- **التنبؤ الذكي بالطلب (`Linear Regression`):** تدريب نموذج انحدار خطي لحظي لكل منتج للتنبؤ بالطلب للأسبوع والأسبوعين والشهر القادم، وحساب الفائض أو العجز مع توصيات شراء فورية.
- **ترتيب الأكثر والأقل طلباً (Meet-in-the-Middle):** مقارنة متقابلة ترتّب المنتجات من الأعلى نزولاً ومن الأقل صعوداً حتى نقطة الوسط لكل فترة زمنية.
- **3 رسومات بيانية تنفيذية (Dark Theme):** مقارنة المخزون الحالي بالتنبؤ، تطور المبيعات عبر الفترات، ومخطط صافي الرصيد (العجز والفائض) لجميع المنتجات.
- **تقارير Excel احترافية (`.xlsx`):** تصدير ملف Excel منسق بـ 3 أوراق عمل منفصلة (`التقرير_الشامل`، `الأكثر_والأقل_طلباً`، `أولويات_الشراء`).
- **لوحة تحكم فاخرة (Gradio BI UI):** واجهة عربية داكنة بالكامل (`RTL`) مع بطاقات مؤشرات الأداء (`KPI Cards`) ودعم رفع ملفات `CSV` و `Excel`.

## 🛠️ التقنيات المستخدمة (Tech Stack)
- **Language:** Python
- **Machine Learning:** Scikit-Learn (`LinearRegression`)
- **Data Processing & Reporting:** Pandas, NumPy, OpenPyXL
- **Visualization & UI:** Matplotlib, Gradio (Custom Dark CSS)

## 🚀 طريقة التشغيل (How to Run)
```bash
git clone [https://github.com/hamed77alotheeb/Smart-Sales-Forecaster.git](https://github.com/hamed77alotheeb/Smart-Sales-Forecaster.git)
cd Smart-Sales-Forecaster
pip install -r requirements.txt
python generate_sales.py
python app.py
```
##👨‍💻 المطوّر (Developer)
حميد العذيب (Hamed Al-Otheeb) — AI & Data Analytics Engineering
