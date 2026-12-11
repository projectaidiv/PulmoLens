import base64
from pathlib import Path
import streamlit as st
from PIL import Image
from model_utils import ready, analyze

st.set_page_config(page_title="PulmoLens", page_icon="🫁", layout="wide")
T = {
 "ar": dict(head="فحص أولي لأشعة الصدر", up="ارفع صورة أشعة صدر أمامية", btn="افحص الأشعة",
   orig="الصورة", heat="المناطق اللي الموديل ركّز عليها", normal="طبيعية (Normal)",
   abnormal="غير طبيعية (Abnormal)", unsure="غير مؤكدة، لازم مراجعة طبيب", score="درجة الاشتباه",
   bad="الصورة دي مش شبه أشعة صدر. ارفع صورة أشعة صدر أمامية واضحة.",
   note="أداة تعليمية وليست تشخيصًا طبيًا. النتيجة الطبيعية لا تستبعد المرض.",
   hnote="الخريطة تقريبية ولا تحدد مكان المرض بدقة.", empty="ارفع صورة علشان تظهر النتيجة هنا.",
   missing="ملفات الموديل مش موجودة في فولدر model."),
 "en": dict(head="Chest X-ray first check", up="Upload a frontal chest X-ray", btn="Check X-ray",
   orig="Image", heat="Where the model looked", normal="Normal", abnormal="Abnormal",
   unsure="Uncertain, a doctor must review it", score="Suspicion score",
   bad="This does not look like a chest X-ray. Upload a clear frontal chest X-ray.",
   note="Educational tool, not a medical diagnosis. A normal result does not rule out disease.",
   hnote="The map is approximate and does not precisely locate disease.", empty="Upload an image to see the result here.",
   missing="Model files are missing from the model folder.")}

logo = base64.b64encode((Path(__file__).parent / "logo.svg").read_bytes()).decode()
a, b = st.columns([4, 1])
a.markdown(f'<img src="data:image/svg+xml;base64,{logo}" width="260">', unsafe_allow_html=True)
lang = "ar" if b.radio("Language", ["العربية", "English"], horizontal=True, label_visibility="collapsed") == "العربية" else "en"
t, d = T[lang], "rtl" if lang == "ar" else "ltr"
st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700&display=swap');
h1,h2,h3,p,label,button {{font-family:'Tajawal',sans-serif!important}}
.block-container {{max-width:1050px;direction:{d}}}
.verdict {{border-inline-start:10px solid var(--c);background:#F2F7F7;padding:18px 22px;font-size:1.6rem;font-weight:700}}
</style>""", unsafe_allow_html=True)
st.title(t["head"])
st.caption(t["note"])
if not ready():
    st.error(t["missing"]); st.stop()

left, right = st.columns([1, 2], gap="large")
with left:
    f = st.file_uploader(t["up"], type=["png", "jpg", "jpeg"])
    go = st.button(t["btn"], type="primary", disabled=f is None, use_container_width=True)
    if f:
        st.image(f, caption=t["orig"], use_container_width=True)
with right:
    if not (f and go):
        st.info(t["empty"]); st.stop()
    try:
        r = analyze(Image.open(f))
    except OSError:
        r = None
    if r is None:
        st.error(t["bad"]); st.stop()
    color = {"normal": "#0F766E", "abnormal": "#C2410C", "unsure": "#B7791F"}[r["label"]]
    st.markdown(f'<div class="verdict" style="--c:{color}">{t[r["label"]]}</div>', unsafe_allow_html=True)
    st.write(f'{t["score"]}: {r["p"]*100:.0f}%')
    st.progress(r["p"])
    st.image(r["heat"], caption=t["heat"], width=420)
    st.caption(t["hnote"])
