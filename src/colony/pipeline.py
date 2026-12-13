"""Bütün aşamaları uçtan uca bağlar. Ara çıktıları da döndürür (gösterim ve rapor için)."""
import cv2

from colony import io, dish, preprocess, segment, separate, measure


def to_channel(img, name):
    """Renkli görüntüden işlenecek tek kanalı seçer."""
    if name == "gray":
        return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    raise ValueError(f"Bilinmeyen kanal: {name}")


def run(img, cfg):
    """img: okunan tam boyutlu BGR görüntü. Tespitler tam boyut koordinatında döner."""
    scale = cfg["io"]["scale"]
    small = io.resize(img, scale)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

    circle = dish.find_dish(gray, cfg["dish"])
    mask = dish.dish_mask(gray.shape, circle, cfg["dish"]["margin_frac"])

    s, p = cfg["segment"], cfg["preprocess"]
    channel = to_channel(small, s["channel"])

    work = channel
    if p["illumination"] == "median":
        work, _ = preprocess.correct_illumination(work, mask, p["bg_ksize"])
    if p["clahe"]:
        work = preprocess.apply_clahe(work, p["clahe_clip"], p["clahe_tile"])

    if s["method"] == "otsu":
        binary, t = segment.otsu_in_mask(work, mask, s["polarity"])
    elif s["method"] == "adaptive":
        binary, t = segment.adaptive_in_mask(work, mask, s["adaptive_block"], s["adaptive_C"], s["polarity"]), None
    else:
        raise ValueError(f"Bilinmeyen eşikleme: {s['method']}")
    cleaned = segment.clean(binary, s["open_ksize"], s["close_ksize"])

    m = cfg["measure"]
    if cfg["separate"]["watershed"]:
        labels, _ = separate.split_touching(cleaned, cfg["separate"]["min_distance"])
    else:
        labels = measure.label_components(cleaned, m["connectivity"])
    dets = measure.regions(labels, m["min_area"], m["min_circularity"])
    for d in dets:                                     # küçültülmüş -> tam boyut koordinatı
        d["x"] /= scale
        d["y"] /= scale

    return {
        "count": len(dets),
        "detections": dets,
        "threshold": t,
        "stages": {"small": small, "channel": channel, "mask": mask, "enhanced": work,
                   "binary": binary, "cleaned": cleaned, "labels": labels},
    }
