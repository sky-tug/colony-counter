"""Visual check of the pipeline: saves the intermediate stages side by side for the first N development images.

Panel: input | preprocessed channel | threshold | cleaned | result (red: detection, green: label)
Run: python scripts/check_pipeline.py
Output: results/pipeline_check/<id>.jpg
"""
import sys
from pathlib import Path

import cv2

sys.path.insert(0, "src")
from colony import io, pipeline  # noqa: E402


def main():
    cfg = io.load_config()
    root = cfg["data"]["root"]
    scale = cfg["io"]["scale"]
    out_dir = Path("results/pipeline_check")
    out_dir.mkdir(parents=True, exist_ok=True)

    ids = io.read_split(cfg["data"]["splits_dir"], "dev")[: cfg["check"]["n_images"]]
    for sample_id in ids:
        img = io.read_image(root, sample_id)
        boxes = io.read_boxes(root, sample_id)
        res = pipeline.run(img, cfg)
        st = res["stages"]

        result = st["small"].copy()
        for x, y, w, h in boxes:
            p1 = (int(x * scale), int(y * scale))
            p2 = (int((x + w) * scale), int((y + h) * scale))
            cv2.rectangle(result, p1, p2, (0, 255, 0), 1)
        for d in res["detections"]:
            cv2.circle(result, (int(d["x"] * scale), int(d["y"] * scale)), 2, (0, 0, 255), -1)

        gray3 = lambda a: cv2.cvtColor(a, cv2.COLOR_GRAY2BGR)  # noqa: E731
        panel = cv2.hconcat([st["small"], gray3(st["enhanced"]), gray3(st["binary"]),
                             gray3(st["cleaned"]), result])
        cv2.imwrite(str(out_dir / f"{sample_id}.jpg"), panel)
        print(f"{sample_id}: predicted={res['count']:4d}  true={len(boxes):4d}  threshold={res['threshold']}")


if __name__ == "__main__":
    main()
