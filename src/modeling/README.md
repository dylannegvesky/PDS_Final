# Modeling and dataset-summary notebooks

Both notebooks read `data/processed/{APT}_hourly.parquet` for EWR, ORD and SFO. Run `src/data/01–06` first.

## `src/eda/00_dataset_summary.ipynb` (about 1 minute)
- The dataset statistics table (Table 2 in the report): flights, modeled hours, runway ends and over-capacity rate per airport, plus train/test rates.
- Positive rates under the stricter, looser and NAS-only label thresholds.
- Label check: excess taxi-out, the share of delay minutes blamed on airspace/weather, and throughput at the same demand.
- Streaks: P(over next hour | over now) vs. P(… | fine now), and persistence accuracy.
- Conditions present in over-capacity hours (low ceiling, thunderstorm, strong wind, snow/ice) at each airport.

Outputs go to `reports/results/dataset_summary/*.csv` and `reports/figures/eda_*.png`.

## `src/modeling/01_models.ipynb` (about 10–20 minutes)
- **Models:** persistence, schedule + calendar logistic regression, full logistic regression, random forest and XGBoost. One of each per airport and horizon (t+1, t+3, t+6).
- **Features:** every `feat_` column except `feat_arr_delay_mean` and `feat_dep_delay_mean`, which are dropped because they use each flight's final delay.
- **Metrics:** PR-AUC, lift (PR-AUC ÷ base rate), ROC-AUC and F1, with day-level bootstrap 95% CIs for XGBoost's lift. Each is reported for all active hours and for "new disruptions" (hours where the airport is fine at t).
- **Ablations:** XGBoost retrained without weather, without runway-wind, without both, without current operations, and with the observed future weather added (perfect forecast).
- **Transfer test:** train at airport A, score airport B (t+1 and t+6).
- **Feature importance:** XGBoost gain by feature group.

**`EVAL` switch (top of the notebook):**
- `"test"` (current setting): train 2023–2025, score Jan–Sep 2026. Every result in the report comes from this run.
- `"val"`: train 2023–2024, score 2025. Used only while developing.

Tuning, thresholds and boosting rounds are always chosen on the last training year, so the scored year is never used for a choice.

Outputs:
- `reports/results/test/`: `main_results.csv`, `lift_all.csv`, `lift_new_disruptions.csv`, `ablations.csv`, `transfer.csv` and `feature_importance.csv`.
- `reports/figures/*_test.png`: quick-look versions of the lift, ablation and transfer plots. The PDFs in the report are made from the CSVs by `paper/scripts/make_eval_floats.py`.
