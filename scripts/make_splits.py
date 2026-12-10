"""Alt küme seçimi ve dev/test bölümlemesi.

Adımlar:
1. Sayılabilir + düşük çözünürlüklü görüntülerin etiket dosyalarını oku.
2. Her görüntünün koloni sayısını bul (etiket kutusu sayısı).
3. Koloni sayısına göre üç yoğunluk grubu yap: az, orta, yoğun.
   Sınırlar elle seçilmez; bütün görüntülerin 1/3 ve 2/3 yüzdelikleri kullanılır.
4. Her gruptan eşit sayıda rastgele görüntü seç (sabit tohumla).
5. Her grubu geliştirme ve test kümesine böl.
6. dev.txt, test.txt ve özet tabloyu (subset.csv) kaydet.

Çalıştırma: python scripts/make_splits.py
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
    """Her görüntü için kimlik, koloni sayısı ve türleri içeren tablo döndürür."""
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
    """Koloni sayısına göre az / orta / yoğun grubunu ekler (1/3 ve 2/3 yüzdelikleri)."""
    q1, q2 = np.quantile(df["count"], [1 / 3, 2 / 3])
    df["density"] = np.where(df["count"] <= q1, "az",
                    np.where(df["count"] <= q2, "orta", "yogun"))
    return df, q1, q2


def main():
    cfg = load_config()
    root = Path(cfg["data"]["root"])
    out_dir = Path(cfg["data"]["splits_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    df = read_labels(root, cfg["data"]["id_first"], cfg["data"]["id_last"])
    print(f"Okunan görüntü: {len(df)}")
    mismatch = (df["count"] != df["count_json"]).sum()
    print(f"colonies_number ile kutu sayısı uyuşmayan: {mismatch}")

    df = df[df["count"] > 0].copy()          # kolonisiz görüntüler sayım için anlamsız
    df, q1, q2 = add_density_group(df)
    print(f"Yoğunluk sınırları: az <= {q1:.0f} < orta <= {q2:.0f} < yogun")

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

    print("\nGrup ve küme başına görüntü sayısı:")
    print(pd.crosstab(subset["density"], subset["split"], margins=True))
    print("\nKoloni sayısı özeti (seçilen alt küme):")
    print(subset.groupby("density")["count"].describe()[["min", "50%", "max"]])
    print("\nTür dağılımı (seçilen alt küme):")
    print(subset["classes"].value_counts())


if __name__ == "__main__":
    main()
