"""Görüntü okuma, boyut alma, etiket okuma, ayar dosyası."""
import json
from pathlib import Path

import cv2
import yaml


def load_config(path="config/default.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)


def read_split(splits_dir, split):
    """dev.txt ya da test.txt içindeki görüntü kimliklerini liste olarak döndürür."""
    text = (Path(splits_dir) / f"{split}.txt").read_text()
    return [int(line) for line in text.split()]


def read_image(root, sample_id):
    """Renkli görüntüyü okur (OpenCV BGR sırasıyla okur). Boyut dosyadan gelir."""
    path = Path(root) / f"{sample_id}.jpg"
    img = cv2.imread(str(path))
    if img is None:
        raise FileNotFoundError(path)
    return img


def read_boxes(root, sample_id):
    """Etiket kutularını (x, y, genişlik, yükseklik) listesi olarak döndürür."""
    with open(Path(root) / f"{sample_id}.json") as f:
        d = json.load(f)
    return [(b["x"], b["y"], b["width"], b["height"]) for b in d.get("labels", [])]


def resize(img, scale):
    """Görüntüyü verilen oranla küçültür. INTER_AREA küçültmede örtüşmeyi (aliasing) azaltır."""
    if scale == 1:
        return img
    return cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
