"""Live demo interface.

Run (from the project root): streamlit run app/demo.py
Pick or upload an image -> intermediate stages in order -> count.
The sidebar settings only affect this session; they do not change the config file.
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

st.set_page_config(page_title="Colony counter", layout="wide")

# Display names (the values in the config file stay the same)
LABELS = {"otsu": "Otsu (global)", "adaptive": "Adaptive mean (local)",
          "none": "Off", "median": "Median background subtraction",
          "dev": "Development", "test": "Test"}

# Hide the developer menu and the "Running" indicator during the presentation
st.markdown("""<style>
[data-testid="stMainMenu"], [data-testid="stStatusWidget"] {display:none;}
</style>""", unsafe_allow_html=True)
st.title("Bacterial colony counting with classical image processing")

with st.sidebar:
    st.header("Settings")
    cfg["segment"]["method"] = st.radio("Thresholding", ["otsu", "adaptive"],
                                        index=["otsu", "adaptive"].index(cfg["segment"]["method"]),
                                        format_func=lambda k: LABELS[k])
    cfg["preprocess"]["illumination"] = st.radio("Illumination correction", ["none", "median"],
                                                 index=["none", "median"].index(cfg["preprocess"]["illumination"]),
                                                 format_func=lambda k: LABELS[k])
    cfg["preprocess"]["clahe"] = st.checkbox("CLAHE", cfg["preprocess"]["clahe"])
    cfg["separate"]["watershed"] = st.checkbox("Watershed separation", cfg["separate"]["watershed"])
    cfg["dish"]["margin_frac"] = st.slider("Dish margin fraction", 0.0, 0.3, float(cfg["dish"]["margin_frac"]), 0.01)
    cfg["measure"]["min_circularity"] = st.slider("Minimum circularity", 0.0, 1.0,
                                                  float(cfg["measure"]["min_circularity"]), 0.05)

source = st.radio("Image source", ["From dataset", "Upload a photo"], horizontal=True)
boxes = None
if source == "From dataset":
    split = st.selectbox("Split", ["dev", "test"], format_func=lambda k: LABELS[k])
    sample_id = st.selectbox("Image id", io.read_split(splits_dir, split))
    img = io.read_image(data_root, sample_id)
    boxes = io.read_boxes(data_root, sample_id)
else:
    up = st.file_uploader("Petri dish photo", type=["jpg", "jpeg", "png"])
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
c1.metric("Colonies found", res["count"])
if boxes is not None:
    c2.metric("Ground truth (labels)", len(boxes))

rgb = lambda a: cv2.cvtColor(a, cv2.COLOR_BGR2RGB)  # noqa: E731
cols = st.columns(3)
cols[0].image(rgb(s["small"]), caption="1. Input")
cols[1].image(s["mask"], caption="2. Dish mask (Hough)")
cols[2].image(s["enhanced"], caption="3. Preprocessed channel")
cols = st.columns(3)
cols[0].image(s["binary"], caption="4. Threshold")
cols[1].image(s["cleaned"], caption="5. Morphological cleaning")
cols[2].image(rgb(result), caption="6. Result (red: detection, green: label)")

with st.expander("Detected colonies"):
    tablo = [{"x (px)": round(d["x"]), "y (px)": round(d["y"]), "area": d["area"],
              "circularity": round(d["circularity"], 2)} for d in res["detections"]]
    st.dataframe(tablo)
