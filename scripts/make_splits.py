"""Subset selection and dev/test split.

Steps:
1. Read the label files of the countable, lower-resolution images.
2. Get each image's colony count (number of label boxes).
3. Make three density groups by colony count: sparse, medium, dense.
   The limits are not chosen by hand; the 1/3 and 2/3 quantiles of all images are used.
4. Pick the same number of random images from each group (fixed seed).
5. Split each group into development and test.
6. Save dev.txt, test.txt and the summary table (subset.csv).

Run: python scripts/make_splits.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml


def load_config(path="config/default.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)


def read_labels(root, first, last):
    """Returns a table with id, colony count and species for every image."""
    rows = []
    for sample_id in range(first, last + 1):
        json_path = root / f"{sample_id}.json"
        if not json_path.exists():
            continue
        with open(json_path) as f:
            d = json.load(f)
        n_boxes = len(d.get("labels", []))
        rows.append({
            "id": sample_id,
            "count": n_boxes,
            "count_json": d.get("colonies_number"),
            "classes": "+".join(sorted(d.get("classes", []))),
        })
    return pd.DataFrame(rows)


def add_density_group(df):
    """Adds the sparse / medium / dense group by colony count (1/3 and 2/3 quantiles)."""
    q1, q2 = np.quantile(df["count"], [1 / 3, 2 / 3])
    df["density"] = np.where(df["count"] <= q1, "sparse",
                    np.where(df["count"] <= q2, "medium", "dense"))
    return df, q1, q2


def main():
    cfg = load_config()
    root = Path(cfg["data"]["root"])
    out_dir = Path(cfg["data"]["splits_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    df = read_labels(root, cfg["data"]["id_first"], cfg["data"]["id_last"])
    print(f"Images read: {len(df)}")
    mismatch = (df["count"] != df["count_json"]).sum()
    print(f"colonies_number differs from box count: {mismatch}")

    df = df[df["count"] > 0].copy()          # images without colonies are meaningless for counting
    df, q1, q2 = add_density_group(df)
    print(f"Density limits: sparse <= {q1:.0f} < medium <= {q2:.0f} < dense")

    n = cfg["splits"]["per_density_group"]
    dev_ratio = cfg["splits"]["dev_ratio"]
    parts = []
    for group, g in df.groupby("density"):
        chosen = g.sample(n=min(n, len(g)), random_state=cfg["seed"])
        n_dev = round(len(chosen) * dev_ratio)
        chosen = chosen.assign(split=["dev"] * n_dev + ["test"] * (len(chosen) - n_dev))
        parts.append(chosen)
    subset = pd.concat(parts).sort_values("id")

    for split in ["dev", "test"]:
        ids = subset.loc[subset["split"] == split, "id"]
        (out_dir / f"{split}.txt").write_text("\n".join(map(str, ids)) + "\n")
    subset.to_csv(out_dir / "subset.csv", index=False)

    print("\nImages per group and split:")
    print(pd.crosstab(subset["density"], subset["split"], margins=True))
    print("\nColony count summary (selected subset):")
    print(subset.groupby("density")["count"].describe()[["min", "50%", "max"]])
    print("\nSpecies distribution (selected subset):")
    print(subset["classes"].value_counts())


if __name__ == "__main__":
    main()
