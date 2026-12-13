"""Canlı gösterim arayüzü.

Çalıştırma (proje kökünden): streamlit run app/demo.py
Görüntü seç ya da yükle -> ara aşamalar sırayla -> sayım sonucu.
Kenar çubuğundaki ayarlar sadece bu oturumu etkiler, config dosyasını değiştirmez.
"""
import copy
import sys
from pathlib import Path

import cv2
import numpy as np
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from colony import io, pipeline  # noqa: E402

cfg = copy.deepcopy(io.load_config(ROOT / "config/default.yaml"))
data_root = ROOT / cfg["data"]["root"]
splits_dir = ROOT / cfg["data"]["splits_dir"]

st.set_page_config(page_title="Koloni sayımı", layout="wide")
st.title("Petri kabında koloni sayımı (klasik görüntü işleme)")

with st.sidebar:
    st.header("Ayarlar")
    cfg["segment"]["method"] = st.radio("Eşikleme", ["otsu", "adaptive"],
                                        index=["otsu", "adaptive"].index(cfg["segment"]["method"]))
    cfg["preprocess"]["illumination"] = st.radio("Aydınlatma düzeltme", ["none", "median"],
                                                 index=["none", "median"].index(cfg["preprocess"]["illumination"]))
    cfg["preprocess"]["clahe"] = st.checkbox("CLAHE", cfg["preprocess"]["clahe"])
    cfg["separate"]["watershed"] = st.checkbox("Havza ile ayırma", cfg["separate"]["watershed"])
    cfg["dish"]["margin_frac"] = st.slider("Kap kenar payı", 0.0, 0.3, float(cfg["dish"]["margin_frac"]), 0.01)
    cfg["measure"]["min_circularity"] = st.slider("En küçük dairesellik", 0.0, 1.0,
                                                  float(cfg["measure"]["min_circularity"]), 0.05)

source = st.radio("Görüntü kaynağı", ["Veri setinden", "Dosya yükle"], horizontal=True)
boxes = None
if source == "Veri setinden":
    split = st.selectbox("Küme", ["dev", "test"])
    sample_id = st.selectbox("Görüntü no", io.read_split(splits_dir, split))
    img = io.read_image(data_root, sample_id)
    boxes = io.read_boxes(data_root, sample_id)
else:
    up = st.file_uploader("Petri kabı fotoğrafı", type=["jpg", "jpeg", "png"])
    if up is None:
        st.stop()
    img = cv2.imdecode(np.frombuffer(up.read(), np.uint8), cv2.IMREAD_COLOR)

res = pipeline.run(img, cfg)
s = res["stages"]
scale = cfg["io"]["scale"]

result = s["small"].copy()
if boxes:
    for x, y, w, h in boxes:
        cv2.rectangle(result, (int(x * scale), int(y * scale)),
                      (int((x + w) * scale), int((y + h) * scale)), (0, 255, 0), 1)
for d in res["detections"]:
    cv2.circle(result, (int(d["x"] * scale), int(d["y"] * scale)), 3, (0, 0, 255), -1)

c1, c2 = st.columns(2)
c1.metric("Bulunan koloni", res["count"])
if boxes is not None:
    c2.metric("Gerçek (etiket)", len(boxes))

rgb = lambda a: cv2.cvtColor(a, cv2.COLOR_BGR2RGB)  # noqa: E731
cols = st.columns(3)
cols[0].image(rgb(s["small"]), caption="1. Girdi")
cols[1].image(s["mask"], caption="2. Kap maskesi (Hough)")
cols[2].image(s["enhanced"], caption="3. Ön işlenmiş kanal")
cols = st.columns(3)
cols[0].image(s["binary"], caption="4. Eşikleme")
cols[1].image(s["cleaned"], caption="5. Morfolojik temizlik")
cols[2].image(rgb(result), caption="6. Sonuç (kırmızı: tespit, yeşil: etiket)")

with st.expander("Koloni tablosu"):
    st.dataframe(res["detections"])
