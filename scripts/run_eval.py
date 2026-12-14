"""Evaluation on one split. Writes per-image results to CSV and prints the summary.

Run:
    python scripts/run_eval.py --split dev --tag baseline
The test split only at the very end, once:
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
    ap.add_argument("--tag", default="run", help="short tag for the result file name")
    ap.add_argument("--final", action="store_true", help="required to unlock the test split")
    args = ap.parse_args()
    if args.split == "test" and not args.final:
        sys.exit("The test split is only for the final measurement. Add --final if you mean it.")

    cfg = io.load_config()
    df = evaluate.evaluate_split(cfg, args.split)

    out_dir = Path("results")
    out_dir.mkdir(exist_ok=True)
    out_csv = out_dir / f"eval_{args.split}_{args.tag}.csv"
    df.to_csv(out_csv, index=False)

    table = {"all": evaluate.summarize(df)}
    for group in ["sparse", "medium", "dense"]:
        table[group] = evaluate.summarize(df[df["density"] == group])
    summary = pd.DataFrame(table).T
    summary.to_csv(out_dir / f"summary_{args.split}_{args.tag}.csv", index_label="group")
    print(summary.to_string())
    print(f"\nPer-image results: {out_csv}")


if __name__ == "__main__":
    main()
