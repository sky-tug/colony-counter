"""Tespitleri etiketlerle eşleştirme ve ölçütler.

Eşleştirme kuralı: Bir tespitin merkezi bir etiket kutusunun içine düşüyorsa ve o kutu
daha önce eşleşmediyse doğru tespit (TP) sayılır. Her kutu en fazla bir kez eşleşir.
    Kesinlik  = TP / (TP + FP)      -> fazla sayımı ölçer
    Duyarlılık = TP / (TP + FN)     -> eksik sayımı ölçer
    F1 = 2 * K * D / (K + D)
"""


def match(detections, boxes):
    """TP, FP, FN sayılarını döndürür. detections: x, y içeren sözlükler; boxes: (x, y, w, h)."""
    used = [False] * len(boxes)
    tp = 0
    for d in detections:
        for i, (bx, by, bw, bh) in enumerate(boxes):
            if not used[i] and bx <= d["x"] <= bx + bw and by <= d["y"] <= by + bh:
                used[i] = True
                tp += 1
                break
    fp = len(detections) - tp
    fn = len(boxes) - tp
    return tp, fp, fn


def summarize(df):
    """Görüntü başına sonuç tablosundan (gt, pred, tp, fp, fn sütunları) özet ölçütleri hesaplar."""
    err = (df["pred"] - df["gt"]).abs()
    tp, fp, fn = df["tp"].sum(), df["fp"].sum(), df["fn"].sum()
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "n": int(len(df)),
        "MAE": round(float(err.mean()), 2),
        "MAPE_%": round(float((err / df["gt"]).mean() * 100), 1),
        "precision": round(float(precision), 3),
        "recall": round(float(recall), 3),
        "F1": round(float(f1), 3),
        "sec_per_img": round(float(df["seconds"].mean()), 3),
    }


def evaluate_split(cfg, split, degrade=None):
    """Bir kümedeki bütün görüntüleri işler, görüntü başına sonuç tablosu döndürür.

    degrade: isteğe bağlı fonksiyon; görüntüyü işlemeden önce bozar (zorluk deneyleri için).
    """
    import time
    from pathlib import Path

    import pandas as pd

    from colony import io, pipeline

    root = cfg["data"]["root"]
    splits_dir = cfg["data"]["splits_dir"]
    density = pd.read_csv(Path(splits_dir) / "subset.csv").set_index("id")["density"]

    rows = []
    for sample_id in io.read_split(splits_dir, split):
        img = io.read_image(root, sample_id)
        if degrade is not None:
            img = degrade(img)
        boxes = io.read_boxes(root, sample_id)
        t0 = time.perf_counter()
        res = pipeline.run(img, cfg)
        seconds = time.perf_counter() - t0
        tp, fp, fn = match(res["detections"], boxes)
        rows.append({"id": sample_id, "density": density[sample_id], "gt": len(boxes),
                     "pred": res["count"], "tp": tp, "fp": fp, "fn": fn, "seconds": seconds})
    return pd.DataFrame(rows)
