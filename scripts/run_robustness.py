"""Robustness experiments (RQ4): noise, blur, contrast, brightness, resolution loss.
Each degradation is applied at the levels in the config; F1 is measured on the development split.

Run: python scripts/run_robustness.py
Output: results/robustness.csv and results/robustness.png
"""
import sys
from pathlib import Path

import cv2
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, "src")
from colony import io, evaluate  # noqa: E402


def make_degrade(kind, level, seed):
    """Returns a function that degrades an image for the given kind and level."""
    rng = np.random.default_rng(seed)

    def degrade(img):
        f = img.astype(np.float32)
        if kind == "noise_sigma":
            f = f + rng.normal(0, level, f.shape)
        elif kind == "blur_sigma":
            if level > 0:
                f = cv2.GaussianBlur(f, (0, 0), level)
        elif kind == "contrast":
            f = f.mean() + level * (f - f.mean())
        elif kind == "brightness":
            f = f + level
        elif kind == "downscale":
            if level < 1:
                h, w = img.shape[:2]
                small = cv2.resize(img, None, fx=level, fy=level, interpolation=cv2.INTER_AREA)
                f = cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR).astype(np.float32)
        return np.clip(f, 0, 255).astype(np.uint8)

    return degrade


def main():
    cfg = io.load_config()
    rows = []
    for kind, levels in cfg["robustness"].items():
        for level in levels:
            df = evaluate.evaluate_split(cfg, "dev", degrade=make_degrade(kind, level, cfg["seed"]))
            row = {"kind": kind, "level": level, **evaluate.summarize(df)}
            rows.append(row)
            print(f"{kind:12s} {level:>7}  F1={row['F1']:.3f}  MAE={row['MAE']}")

    out = pd.DataFrame(rows)
    Path("results").mkdir(exist_ok=True)
    out.to_csv("results/robustness.csv", index=False)

    kinds = list(cfg["robustness"].keys())
    fig, axes = plt.subplots(1, len(kinds), figsize=(4 * len(kinds), 3.2), sharey=True)
    for ax, kind in zip(axes, kinds):
        d = out[out["kind"] == kind]
        ax.plot(range(len(d)), d["F1"], marker="o")
        ax.set_xticks(range(len(d)), [str(v) for v in d["level"]])
        ax.set_title(kind)
        ax.set_xlabel("level")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("F1 (dev)")
    axes[0].set_ylim(0, 1)
    fig.tight_layout()
    fig.savefig("results/robustness.png", dpi=150)
    print("\nSaved: results/robustness.csv, results/robustness.png")


if __name__ == "__main__":
    main()
