"""Visual check of dish detection: draws the detected circle on the first N development images.

Run: python scripts/check_dish.py
Output: results/dish_check/<id>.jpg
"""
import sys
from pathlib import Path

import cv2

sys.path.insert(0, "src")
from colony import io, dish  # noqa: E402


def main():
    cfg = io.load_config()
    root = cfg["data"]["root"]
    out_dir = Path("results/dish_check")
    out_dir.mkdir(parents=True, exist_ok=True)

    ids = io.read_split(cfg["data"]["splits_dir"], "dev")[: cfg["check"]["n_images"]]
    found = 0
    for sample_id in ids:
        img = io.resize(io.read_image(root, sample_id), cfg["io"]["scale"])
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        circle = dish.find_dish(gray, cfg["dish"])
        mask = dish.dish_mask(gray.shape, circle, cfg["dish"]["margin_frac"])

        vis = img.copy()
        if circle is not None:
            found += 1
            cx, cy, r = map(int, circle)
            cv2.circle(vis, (cx, cy), r, (0, 0, 255), 2)                 # red: detected dish
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(vis, contours, -1, (0, 255, 0), 2)              # green: area that will be used
        cv2.imwrite(str(out_dir / f"{sample_id}.jpg"), vis)
        print(f"{sample_id}: size={img.shape[1]}x{img.shape[0]} circle={circle}")

    print(f"\nDish found: {found}/{len(ids)}  ->  {out_dir}/")


if __name__ == "__main__":
    main()
