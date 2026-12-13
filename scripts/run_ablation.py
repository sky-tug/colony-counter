"""Ablasyon: son ayarlardan (config/default.yaml) başlayıp her aşamayı tek tek değiştirir.
Her satır: o aşama olmasaydı (ya da diğer seçenek kullanılsaydı) dev kümesinde sonuç ne olurdu.

Çalıştırma: python scripts/run_ablation.py
Çıktı: results/ablation.csv
"""
import copy
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, "src")
from colony import io, evaluate  # noqa: E402
from sweep import set_param  # noqa: E402  (scripts/sweep.py)


def variants(cfg):
    """(ad, değiştirilecek ayar, yeni değer) listesi. Değer son ayarın tersidir."""
    illum = cfg["preprocess"]["illumination"]
    method = cfg["segment"]["method"]
    return [
        ("son ayarlar", None, None),
        ("aydınlatma düzeltme: " + ("kapalı" if illum == "median" else "açık"),
         "preprocess.illumination", "none" if illum == "median" else "median"),
        ("CLAHE: " + ("kapalı" if cfg["preprocess"]["clahe"] else "açık"),
         "preprocess.clahe", not cfg["preprocess"]["clahe"]),
        ("eşikleme: " + ("adaptive" if method == "otsu" else "otsu"),
         "segment.method", "adaptive" if method == "otsu" else "otsu"),
        ("havza: " + ("kapalı" if cfg["separate"]["watershed"] else "açık"),
         "separate.watershed", not cfg["separate"]["watershed"]),
        ("dairesellik süzgeci yok", "measure.min_circularity", 0.0),
        ("kenar payı 0.05", "dish.margin_frac", 0.05),
    ]


def main():
    sys.path.insert(0, "scripts")
    base = io.load_config()
    rows = []
    for name, param, value in variants(base):
        cfg = copy.deepcopy(base)
        if param:
            set_param(cfg, param, value)
        df = evaluate.evaluate_split(cfg, "dev")
        row = {"varyant": name, **evaluate.summarize(df)}
        for group in ["az", "orta", "yogun"]:
            row[f"F1_{group}"] = evaluate.summarize(df[df["density"] == group])["F1"]
        rows.append(row)
        print(f"{name:35s} F1={row['F1']:.3f}  MAE={row['MAE']}")
    out = pd.DataFrame(rows)
    Path("results").mkdir(exist_ok=True)
    out.to_csv("results/ablation.csv", index=False)
    print("\n" + out.to_string(index=False))


if __name__ == "__main__":
    main()
