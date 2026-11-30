# Modeling and EDA-numbers notebooks

Both notebooks read `data/processed/{APT}_hourly.parquet` for every airport in `STUDY_AIRPORTS`. Run `src/data/01–06` first, with EWR, ORD and SFO in the config.

## `src/eda/00_dataset_summary.ipynb` (about 1 minute)
Numbers and figures for slides 3, 4 and 11:
- The slide 3 table: flights, modeled hours, runway ends and over-capacity rate per airport, plus train/test rates.
- Label sensitivity rates for backup slide 11.
- Label check: excess taxi-out, the share of delay minutes blamed on airspace/weather, and throughput at the same demand.
- Streaks: P(over next hour | over now) vs. P(… | fine now), and persistence accuracy.
- Conditions present in over-capacity hours (low ceiling, thunderstorm, strong wind, snow/ice) at each airport.

Outputs go to `reports/results/dataset_summary/*.csv` and `reports/figures/eda_*.png`.

## `src/modeling/01_models.ipynb` (about 10–20 minutes)
- **Models:** persistence, schedule + calendar logistic regression, full logistic regression, random forest and XGBoost. One of each per airport and horizon (t+1, t+3, t+6).
- **Metrics:** PR-AUC, lift (PR-AUC ÷ base rate), ROC-AUC, F1 and Brier score, with day-level bootstrap 95% CIs. Each is reported for all active hours and for "new disruptions" (hours where the airport is fine at t).
- **Ablations:** − weather, − runway-wind, − both, − current ops, − delay means, − derived features, + perfect forecast.
- **Transfer test:** train on airport A, score airport B.
- **Feature importance:** gain share by feature group.

**`EVAL` switch (top of the notebook):**
- `"val"`, the default: train 2023–2024, score 2025. Use this while trying things.
- `"test"`: train 2023–2025, score Jan–Sep 2026. Run it **once** at the end; those are the slide numbers.

Tuning, thresholds and boosting rounds are always chosen on the last training year, so the scored year is never used for a choice.

Outputs:
- `reports/results/{val|test}/`: `slide7_lift_*.csv` is the slide 7 table, `ablations.csv`, `transfer.csv`, and `summary.txt` with one line per airport-horizon for the speaker notes.
- `reports/figures/*_{val|test}.png`: lift vs. horizon, ablation bars and the transfer heatmap.

**Derived features.** `ADD_DERIVED = True` adds 5 leak-free weather-trend features: 3-hour pressure change, dewpoint spread, 3-hour ceiling and visibility change, and thunderstorm in the last 3 h. The `− derived` ablation shows whether they help. Turn them off if they don't.

**Note on `feat_arr_delay_mean` / `feat_dep_delay_mean`.** These are grouped by *scheduled* hour and use each flight's final delay. A flight scheduled at hour t that leaves 3 hours late adds its full 180 minutes to hour t, which is more than anyone knows at the end of hour t. The pipeline's leakage check works at the hourly level, so it can't catch this. The `− delay means` ablation measures how much the model leans on them. If the drop is large, consider removing them from the main model.
