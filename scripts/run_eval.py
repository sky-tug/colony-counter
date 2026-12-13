"""Bir kümede ölçüm. Görüntü başına sonuçları CSV'ye, özeti ekrana yazar.

Çalıştırma:
    python scripts/run_eval.py --split dev --tag baseline
Test kümesi sadece en sonda, bir kez:
    python scripts/run_eval.py --split test --tag final --final
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, "src")
from colony import io, evaluate  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="dev", choices=["dev", "test"])
    ap.add_argument("--tag", default="run", help="sonuç dosyasının adı için kısa etiket")
    ap.add_argument("--final", action="store_true", help="test kümesini açmak için gerekli")
    args = ap.parse_args()
    if args.split == "test" and not args.final:
        sys.exit("Test kümesi sadece son ölçümde kullanılır. Bilerek çalıştırıyorsan --final ekle.")

    cfg = io.load_config()
    df = evaluate.evaluate_split(cfg, args.split)

    out_dir = Path("results")
    out_dir.mkdir(exist_ok=True)
    out_csv = out_dir / f"eval_{args.split}_{args.tag}.csv"
    df.to_csv(out_csv, index=False)

    table = {"hepsi": evaluate.summarize(df)}
    for group in ["az", "orta", "yogun"]:
        table[group] = evaluate.summarize(df[df["density"] == group])
    summary = pd.DataFrame(table).T
    summary.to_csv(out_dir / f"summary_{args.split}_{args.tag}.csv")
    print(summary.to_string())
    print(f"\nGörüntü başına sonuçlar: {out_csv}")


if __name__ == "__main__":
    main()
