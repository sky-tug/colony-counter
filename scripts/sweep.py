"""Parameter sweep: tries one parameter at several values and measures on the development split.
Runs on dev only (tuning by looking at the test split would be leakage).

Example:
    python scripts/sweep.py --param measure.min_circularity --values 0 0.3 0.5 0.6 0.7 0.8
Output: results/sweep_<param>.csv
"""
import argparse
import copy
import sys
from pathlib import Path

import pandas as pd
import yaml

sys.path.insert(0, "src")
from colony import io, evaluate  # noqa: E402


def set_param(cfg, dotted, value):
    """Sets a config value by its dotted name, e.g. 'measure.min_circularity'."""
    *path, last = dotted.split(".")
    node = cfg
    for key in path:
        node = node[key]
    node[last] = value


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--param", required=True)
    ap.add_argument("--values", nargs="+", required=True)
    args = ap.parse_args()

    base = io.load_config()
    rows = []
    for raw in args.values:
        value = yaml.safe_load(raw)                    # "0.5" -> 0.5, "7" -> 7, "otsu" -> "otsu"
        cfg = copy.deepcopy(base)
        set_param(cfg, args.param, value)
        df = evaluate.evaluate_split(cfg, "dev")
        row = {args.param: value, **evaluate.summarize(df)}
        for group in ["sparse", "medium", "dense"]:
            row[f"F1_{group}"] = evaluate.summarize(df[df["density"] == group])["F1"]
        rows.append(row)
        print(row)

    out = pd.DataFrame(rows)
    Path("results").mkdir(exist_ok=True)
    out.to_csv(f"results/sweep_{args.param}.csv", index=False)
    print("\n" + out.to_string(index=False))


if __name__ == "__main__":
    main()
