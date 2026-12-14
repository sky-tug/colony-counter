"""Ablation: starts from the final settings (config/default.yaml) and changes one stage at a time.
Each row: what the development result would be without that stage (or with the other option).

Run: python scripts/run_ablation.py
Output: results/ablation.csv
"""
import copy
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, "src")
from colony import io, evaluate  # noqa: E402
from sweep import set_param  # noqa: E402  (scripts/sweep.py)


def variants(cfg):
    """List of (name, setting to change, new value). The value is the opposite of the final setting."""
    illum = cfg["preprocess"]["illumination"]
    method = cfg["segment"]["method"]
    return [
        ("final settings", None, None),
        ("illumination correction: " + ("off" if illum == "median" else "on"),
         "preprocess.illumination", "none" if illum == "median" else "median"),
        ("CLAHE: " + ("off" if cfg["preprocess"]["clahe"] else "on"),
         "preprocess.clahe", not cfg["preprocess"]["clahe"]),
        ("threshold: " + ("adaptive" if method == "otsu" else "otsu"),
         "segment.method", "adaptive" if method == "otsu" else "otsu"),
        ("watershed: " + ("off" if cfg["separate"]["watershed"] else "on"),
         "separate.watershed", not cfg["separate"]["watershed"]),
        ("no circularity filter", "measure.min_circularity", 0.0),
        ("dish margin 0.05", "dish.margin_frac", 0.05),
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
        row = {"variant": name, **evaluate.summarize(df)}
        for group in ["sparse", "medium", "dense"]:
            row[f"F1_{group}"] = evaluate.summarize(df[df["density"] == group])["F1"]
        rows.append(row)
        print(f"{name:35s} F1={row['F1']:.3f}  MAE={row['MAE']}")
    out = pd.DataFrame(rows)
    Path("results").mkdir(exist_ok=True)
    out.to_csv("results/ablation.csv", index=False)
    print("\n" + out.to_string(index=False))


if __name__ == "__main__":
    main()
