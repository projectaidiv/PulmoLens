# PulmoLens: فحص أشعة الصدر (Normal / Abnormal)

## 1) GitHub
ارفع كل ملفات المشروع (بما فيها فولدر `.streamlit`) على مستودع جديد.

## 2) التدريب على Colab (من غير أي تدخل)
1. ارفع `training/train_all.ipynb` على https://colab.research.google.com
2. Runtime ← Change runtime type ← **T4 GPU** ← Save.
3. Runtime ← **Run all**، وسيبه (حوالي 10 لـ 15 دقيقة غير وقت تحميل الداتا). بيحمّل الداتا من Kaggle ويدرّب الموديل والبوابة لوحده.
4. في الآخر هينزل `PulmoLens_model_files.zip`: فكه **على فولدر المشروع** ووافق على الاستبدال (بيحط `model.keras` و `gate.keras` و `meta.npz` في `model/` ويحدّث `requirements.txt`).
5. ارفع الملفات الجديدة على GitHub. لو الموديل أكبر من 25MB ارفعه بـ GitHub Desktop.

## 3) Streamlit Cloud
New app ← اختار المستودع ← Main file = `app.py` ← من Advanced settings اختار **Python 3.12** ← Deploy.

> مشروع تعليمي وليس تشخيصًا طبيًا.
