import requests
import pandas as pd
import streamlit as st

BASE_URL = "https://api.elsevier.com/content/search/scopus"

st.set_page_config(page_title="البحث في Scopus", page_icon="🔎", layout="wide")
st.markdown("<style>html,body,[class*='css']{direction:rtl;text-align:right}</style>",
            unsafe_allow_html=True)
st.title("🔎 البحث في Scopus")

# ---------- الشريط الجانبي: بيانات الدخول ----------
with st.sidebar:
    st.header("بيانات الدخول")
    # يقرأ المفتاح من Secrets إن وُجد، وإلا يطلبه من المستخدم
    default_key = st.secrets.get("ELSEVIER_API_KEY", "") if hasattr(st, "secrets") else ""
    api_key = st.text_input("Elsevier API Key", value=default_key, type="password")
    inst_token = st.text_input("Institutional Token (اختياري)", type="password",
                               help="مطلوب فقط إذا كنت خارج شبكة الجامعة.")
    st.caption("احصل على المفتاح من https://dev.elsevier.com/apikey/manage")

# ---------- نموذج البحث ----------
FIELDS = {
    "العنوان": "TITLE",
    "العنوان + الملخص + الكلمات المفتاحية": "TITLE-ABS-KEY",
    "المؤلف": "AUTH",
    "اسم المجلة": "SRCTITLE",
    "الجهة/الجامعة": "AFFIL",
    "DOI": "DOI",
    "ISSN": "ISSN",
}
c1, c2, c3 = st.columns([2, 4, 1])
field = c1.selectbox("البحث في", list(FIELDS))
term = c2.text_input("كلمات البحث", placeholder="machine learning")
count = c3.selectbox("عدد النتائج", [10, 25, 50, 100], index=1)

c4, c5, c6 = st.columns(3)
year_from = c4.number_input("من سنة", 1900, 2100, 2020)
year_to = c5.number_input("إلى سنة", 1900, 2100, 2026)
only_oa = c6.checkbox("الوصول المفتوح فقط")

raw_query = st.text_input("أو اكتب استعلام Scopus متقدماً (يتجاوز الحقول أعلاه)",
                          placeholder='TITLE-ABS-KEY("deep learning") AND PUBYEAR > 2020')

def build_query():
    if raw_query.strip():
        return raw_query.strip()
    if not term.strip():
        return ""
    q = f'{FIELDS[field]}({term.strip()})'
    q += f" AND PUBYEAR > {int(year_from) - 1} AND PUBYEAR < {int(year_to) + 1}"
    if only_oa:
        q += " AND OPENACCESS(1)"
    return q

def fetch(query, total):
    headers = {"X-ELS-APIKey": api_key, "Accept": "application/json"}
    if inst_token:
        headers["X-ELS-Insttoken"] = inst_token
    rows, start, page = [], 0, 25  # الحد الأقصى للصفحة 25
    n_found = 0
    while start < total:
        r = requests.get(BASE_URL, headers=headers, timeout=30,
                         params={"query": query, "start": start,
                                 "count": min(page, total - start)})
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
        data = r.json()["search-results"]
        n_found = int(data.get("opensearch:totalResults", 0))
        entries = data.get("entry", [])
        if not entries or "error" in entries[0]:
            break
        for e in entries:
            doi = e.get("prism:doi", "")
            rows.append({
                "العنوان": e.get("dc:title", ""),
                "المؤلف الأول": e.get("dc:creator", ""),
                "المجلة": e.get("prism:publicationName", ""),
                "التاريخ": e.get("prism:coverDate", ""),
                "الاستشهادات": int(e.get("citedby-count", 0) or 0),
                "النوع": e.get("subtypeDescription", ""),
                "DOI": doi,
                "رابط": f"https://doi.org/{doi}" if doi else "",
            })
        start += page
        if start >= n_found:
            break
    return rows, n_found

if st.button("🔍 بحث", type="primary"):
    q = build_query()
    if not api_key:
        st.error("أدخل مفتاح Elsevier API في الشريط الجانبي.")
    elif not q:
        st.warning("اكتب كلمات البحث أولاً.")
    else:
        st.code(q, language="text")
        try:
            with st.spinner("جارٍ البحث..."):
                rows, n_found = fetch(q, count)
            st.success(f"إجمالي النتائج في Scopus: {n_found:,} — المعروض: {len(rows)}")
            if rows:
                df = pd.DataFrame(rows)
                st.dataframe(df, use_container_width=True, hide_index=True,
                             column_config={"رابط": st.column_config.LinkColumn("رابط")})
                st.download_button("⬇️ تنزيل CSV",
                                   df.to_csv(index=False).encode("utf-8-sig"),
                                   "scopus_results.csv", "text/csv")
        except Exception as ex:
            st.error(f"فشل الطلب: {ex}")
