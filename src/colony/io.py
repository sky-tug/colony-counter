"""Reading images, labels, splits and the config file."""
import json
from pathlib import Path

import cv2
import yaml


def load_config(path="config/default.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)


def read_split(splits_dir, split):
    """Returns the image ids listed in dev.txt or test.txt."""
    text = (Path(splits_dir) / f"{split}.txt").read_text()
    return [int(line) for line in text.split()]


def read_image(root, sample_id):
    """Reads the colour image (OpenCV uses BGR order). The size comes from the file."""
    path = Path(root) / f"{sample_id}.jpg"
    img = cv2.imread(str(path))
    if img is None:
        raise FileNotFoundError(path)
    return img


def read_boxes(root, sample_id):
    """Returns the label boxes as a list of (x, y, width, height)."""
    with open(Path(root) / f"{sample_id}.json") as f:
        d = json.load(f)
    return [(b["x"], b["y"], b["width"], b["height"]) for b in d.get("labels", [])]


def resize(img, scale):
    """Downscales the image by the given factor. INTER_AREA reduces aliasing when shrinking."""
    if scale == 1:
        return img
    return cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
