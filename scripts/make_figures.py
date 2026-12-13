"""Rapor şekilleri.
1. Seçilen görüntüler için ara aşamalar yan yana (başlıklı).
2. Her parametre taraması için F1 / kesinlik / duyarlılık grafiği.

Çalıştırma: python scripts/make_figures.py --ids 13150 13237 13142
Çıktı: results/figures/
"""
import argparse
import sys
from pathlib import Path

import cv2
import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, "src")
from colony import io, pipeline  # noqa: E402


def stage_figure(cfg, sample_id, out_dir):
    root, scale = cfg["data"]["root"], cfg["io"]["scale"]
    img = io.read_image(root, sample_id)
    boxes = io.read_boxes(root, sample_id)
    res = pipeline.run(img, cfg)
    st = res["stages"]

    result = st["small"].copy()
    for x, y, w, h in boxes:
        cv2.rectangle(result, (int(x * scale), int(y * scale)),
                      (int((x + w) * scale), int((y + h) * scale)), (0, 255, 0), 1)
    for d in res["detections"]:
        cv2.circle(result, (int(d["x"] * scale), int(d["y"] * scale)), 2, (0, 0, 255), -1)

    panels = [("(a) girdi", cv2.cvtColor(st["small"], cv2.COLOR_BGR2RGB), None),
              ("(b) kap maskesi", st["mask"], "gray"),
              ("(c) ön işlenmiş", st["enhanced"], "gray"),
              ("(d) eşikleme", st["binary"], "gray"),
              ("(e) morfoloji", st["cleaned"], "gray"),
              (f"(f) sonuç: {res['count']} / gerçek {len(boxes)}", cv2.cvtColor(result, cv2.COLOR_BGR2RGB), None)]
    fig, axes = plt.subplots(1, len(panels), figsize=(3 * len(panels), 3.3))
    for ax, (title, im, cmap) in zip(axes, panels):
        ax.imshow(im, cmap=cmap)
        ax.set_title(title, fontsize=9)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(out_dir / f"stages_{sample_id}.png", dpi=150)
    plt.close(fig)


def sweep_figures(out_dir):
    for csv in sorted(Path("results").glob("sweep_*.csv")):
        df = pd.read_csv(csv)
        param = df.columns[0]
        fig, ax = plt.subplots(figsize=(4.5, 3.2))
        x = range(len(df))
        for col in ["F1", "precision", "recall"]:
            ax.plot(x, df[col], marker="o", label=col)
        ax.set_xticks(x, [str(v) for v in df[param]])
        ax.set_xlabel(param)
        ax.set_ylim(0, 1)
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(out_dir / f"{csv.stem}.png", dpi=150)
        plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", nargs="*", type=int, default=[])
    args = ap.parse_args()
    cfg = io.load_config()
    out_dir = Path("results/figures")
    out_dir.mkdir(parents=True, exist_ok=True)
    for sample_id in args.ids:
        stage_figure(cfg, sample_id, out_dir)
    sweep_figures(out_dir)
    print(f"Şekiller: {out_dir}/")


if __name__ == "__main__":
    main()
