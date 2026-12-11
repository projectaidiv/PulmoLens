"""تحميل الموديل، رفض الصور الغلط، النتيجة، وخريطة التركيز (Grad-CAM)."""
from pathlib import Path
import numpy as np
import streamlit as st
from PIL import Image, ImageOps

DIR = Path(__file__).parent / "model"

def ready():
    return (DIR / "model.keras").exists() and (DIR / "meta.npz").exists() and (DIR / "gate.keras").exists()

@st.cache_resource
def load():
    from tensorflow import keras
    m = keras.models.load_model(DIR / "model.keras", compile=False)
    parts = keras.Model(m.input, [m.get_layer("top_activation").output,
                                  m.get_layer("gap").output, m.output])
    return m, parts, dict(np.load(DIR / "meta.npz"))

@st.cache_resource
def load_gate():
    """موديل البوابة: هل دي أشعة صدر أصلًا؟"""
    from tensorflow import keras
    return keras.models.load_model(DIR / "gate.keras", compile=False)

def analyze(img):
    import tensorflow as tf
    img = ImageOps.exif_transpose(img).convert("RGB").resize((224, 224))
    x = np.asarray(img, dtype="float32")
    if np.mean(x.max(axis=2) - x.min(axis=2)) > 15:  # الأشعة رمادية
        return None
    gray = np.repeat(np.asarray(img.convert("L"), dtype="float32")[..., None], 3, axis=2)
    if float(load_gate()(gray[None], training=False)[0, 0]) < 0.9:  # البوابة
        return None
    m, parts, meta = load()
    w = m.get_layer("out").get_weights()[0][:, 0]
    maps, feat, out = [v.numpy()[0] for v in parts(x[None], training=False)]
    diff = feat - meta["mean"]
    if diff @ meta["precision"] @ diff > meta["max_dist"]:  # بعيدة عن أشعة الصدر
        return None
    p = float(out[0])
    label = "abnormal" if p >= meta["high"] else "normal" if p <= meta["low"] else "unsure"
    # الطبقات بعد maps هي متوسط ثم Dense، فأوزان Dense = أهمية كل خريطة
    cam = np.maximum(maps @ w, 0)
    cam = cam / (cam.max() + 1e-8)
    cam = tf.image.resize(cam[..., None], (224, 224)).numpy()
    heat = x * (1 - 0.5 * cam) + np.array([255, 90, 0]) * 0.5 * cam
    return {"p": p, "label": label, "heat": Image.fromarray(heat.astype("uint8"))}
