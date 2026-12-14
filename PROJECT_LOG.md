# Project status and decision log

## Current phase
A8–A9 · Report and presentation

## Next step
Review the report and slides; rehearse the defence questions.

## Measurement history (development split, 90 images)
| Version | MAE | Precision | Recall | F1 | Note |
|---|---|---|---|---|---|
| baseline (A2) | 32.43 | 0.279 | 0.729 | 0.404 | grey + Otsu + opening/closing, margin 0.10 |
| + circularity 0.5 | 27.82 | 0.296 | 0.697 | 0.416 | sweep: 0, 0.3, 0.5, 0.6, 0.7, 0.8 |
| + dish margin 0.18 | 8.23 | 0.740 | 0.571 | 0.645 | sweep 0.05–0.20; F1 sparse 0.289, medium 0.541, dense 0.732 |
| illumination correction (median) | 15.03 | 0.585 | 0.721 | 0.646 | not adopted: sparse F1 fell to 0.138 |
| + adaptive threshold | 5.60 | 0.837 | 0.731 | 0.781 | F1 sparse 0.638, medium 0.728, dense 0.814 |
| watershed on | 6.24 | 0.712 | 0.799 | 0.753 | not adopted: F1 sparse 0.510, medium 0.622, dense 0.835; time 0.021 -> 0.036 s |

## Decisions
- 2026-12-09: Folder layout set up following section 8 of the project kickoff document.
- 2026-12-10: Data: countable + lower resolution (ids 12994–17417, 4,424 images, 2048x2048). Density groups from the 1/3 and 2/3 quantiles: sparse <= 5 < medium <= 23 < dense. 50 per group (30 dev + 20 test), seed 42.
- 2026-12-10: In 157 images colonies_number differs from the box count; the box count is used.
- 2026-12-10: Processing at scale 0.25 (512x512). Dish margin 0.10 (by eye; to be tuned in A3).
- 2026-12-10: Baseline errors: (1) the inner dish wall is counted as colonies in the form of arcs, (2) the bright centre breaks Otsu, especially on sparse dishes (single-peaked histogram).
- 2026-12-12: min_circularity = 0.5 chosen (highest dev F1). 0.8 lowered MAE (24.96) but cut recall to 0.608; F1 is the criterion.
- 2026-12-12: margin_frac = 0.18 chosen (highest dev F1). Real colonies near the wall are lost; recall fell to 0.571.
- 2026-12-12 (RQ2): Adaptive threshold chosen (F1 0.781, Otsu 0.645). Largest gain on sparse dishes (0.289 -> 0.638): Otsu split the background when the histogram had one peak.
- 2026-12-12: Illumination correction (median) not adopted at this step: it helped medium/dense but hurt sparse dishes; overall F1 unchanged.
- 2026-12-12 (RQ3): Watershed left off. It raised recall (0.731 -> 0.799) but split single colonies and lowered precision (0.837 -> 0.712); small gain on dense only.
- 2026-12-12 TEST (once, --final): MAE 5.67, P 0.849, R 0.712, F1 0.775 (sparse 0.629, medium 0.746, dense 0.798). Consistent with dev 0.781.
- 2026-12-12 Ablation (after the test run): illumination correction + adaptive threshold gives dev F1 0.827. Settings were not changed at this point; noted as future work. CLAHE harmful (0.340), margin 0.05 very poor (0.320), circularity filter has no effect in the final settings (0.781).
- 2026-12-12 Robustness: noise sigma 40 -> F1 0.318, blur 16 -> 0.517; contrast, brightness and resolution have little effect (0.78–0.85).
- 2026-12-13 v2 (author's decision: re-measure the test split with the new setting): illumination correction on. Dev F1 0.827 (MAE 4.81), test F1 0.833 (MAE 4.42, P 0.938, R 0.750; sparse 0.887, medium 0.784, dense 0.842). Because it was chosen after the test split had been seen, the report gives it separately from 0.775 and says so clearly.
- 2026-12-13: Demo can be started from a desktop icon (`scripts/install_shortcut.sh`, `scripts/start_demo.sh`, `scripts/stop_demo.sh`). Demo UI in English with a dark theme (`.streamlit/config.toml`).
- 2026-12-14: Whole repository translated to English (code comments, messages, file names, density group names az/orta/yogun -> sparse/medium/dense). Existing result CSVs were relabelled with a one-off script; no number changed.

## External components
None. Only libraries: OpenCV, scikit-image, NumPy, SciPy, pandas, matplotlib, PyYAML, Streamlit.
