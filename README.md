# colony-counter

Automated bacterial colony counting on Petri dish images (AGAR dataset) using classical image processing.
CENG471 Introduction to Image Processing, 2026–2027 Fall, Gazi University.

Pipeline: downscale → Hough dish mask → grey scale → median illumination correction → adaptive threshold →
morphology → connected components with area and circularity filters. No training data is used.

Results (test split, 60 images): F1 0.775, MAE 5.67 with the pre-registered settings;
F1 0.833, MAE 4.42 with illumination correction, chosen after the test run (see `PROJECT_LOG.md`).

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Data
AGAR dataset: https://agar.neurosys.com (CC BY-NC 2.0). The images are not included in this repository.
Link the dataset folder to `data/agar`:
```bash
ln -s /path/to/AGAR_dataset data/agar
```
Only the split files (`data/splits/dev.txt`, `test.txt`, `subset.csv`) are committed.

## Running
```bash
python scripts/make_splits.py                                  # dev/test split, seed 42
python scripts/run_eval.py --split dev --tag final_dev         # evaluate on development
python scripts/sweep.py --param segment.method --values otsu adaptive
python scripts/run_ablation.py
python scripts/run_robustness.py
python scripts/run_eval.py --split test --tag final --final    # test split, once, at the end
python scripts/make_figures.py --ids 13150 13237 13142
```

## Demo
```bash
streamlit run app/demo.py
```
Or run `bash scripts/install_shortcut.sh` once and start the demo from the "Colony Counter" desktop icon.

## Layout
| Path | Role |
|---|---|
| `config/default.yaml` | all parameters |
| `src/colony/` | image processing library (io, dish, preprocess, segment, separate, measure, pipeline, evaluate) |
| `scripts/` | experiments, figures, demo launcher |
| `app/demo.py` | Streamlit demo |
| `results/` | CSV results and figures |
| `PROJECT_LOG.md` | decision log with every measured result |
