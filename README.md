# تطبيق البحث في Scopus

## التشغيل على GitHub Codespaces
1. ارفع هذا المجلد إلى مستودع GitHub.
2. اضغط **Code ← Codespaces ← Create codespace on main**.
3. سيعمل التطبيق تلقائياً على المنفذ 8501 (اضغط Open in Browser).
4. أدخل مفتاح Elsevier API في الشريط الجانبي.

## النشر المجاني على Streamlit Community Cloud
1. اربط حساب GitHub في https://share.streamlit.io واختر المستودع و `app.py`.
2. من Settings ← Secrets أضف:  `ELSEVIER_API_KEY = "مفتاحك"`

## ملاحظات
- لا تكتب المفتاح داخل الكود ولا ترفعه إلى GitHub.
- Scopus API يعتمد على **API Key** (وInstitutional Token اختياري) وليس اسم المستخدم وكلمة المرور.
