# Where we are and what's left

*Updated 2026-11-28. Slides are due to Prof. Wang on **Dec 1**; we present on **Dec 3**.*

## The project in 30 seconds

We predict whether an airport will be **over capacity 1, 3 or 6 hours from now**. Each row of the dataset is one airport-hour. The label is yes/no, so this is **binary classification**.

The data is all public:
- **BTS** flight records: schedules, delays and their causes, cancellations
- **NOAA** hourly weather
- **FAA** runway layouts, which we combine with wind to count usable runways

This changed from the proposal: it's no longer daily, United-only or EWR-only. We now cover **EWR, ORD and SFO**, because the professor wanted us to go beyond one airline and one airport.

## What's done

- **Data pipeline**, notebooks `src/data/01`–`06`. It builds `data/processed/EWR_hourly.parquet`: one row per hour, about 90 features, labels for t+1/t+3/t+6, and a train/test split. Leakage and sanity checks are built in.
- **EWR dataset** is built: about 30k modeled hours, ~16% over capacity.
- **Slide deck draft**, shared separately (it isn't in git). The intro, data, method and setup slides are mostly written. The EDA, results and ablation slides are placeholders.

## Read these first (in this order)

1. `README.md`: repo layout and how to run the pipeline
2. `reports/dataset.md`: what every column means. **Give this to your AI assistant.**
3. `reports/initial_findings.md`: early EWR exploration, useful hints on what to expect

## What's left

You decide how to approach each part. These are starting points, not instructions.

### 1. Add ORD and SFO (small)
Add two lines to `STUDY_AIRPORTS` in `src/config.ipynb`, then rerun `src/data/01`–`06`:
```python
"ORD": {"ghcnh_station": "USW00094846"},
"SFO": {"ghcnh_station": "USW00023234"},
```
Check the station IDs against the GHCNh station list. The FAA runway CSVs (`APT_*.csv`) need to be in `data/raw/nasr/`.

### 2. EDA → `src/eda/`
Find 2–3 insights that explain our design choices, ideally comparing the three airports. Some ideas:
- Does the label look like real capacity loss at every airport? For example, longer taxi times and fewer flights moved at the same demand.
- Disruptions come in streaks: an over-capacity hour is usually followed by another.
- Different airports have different causes: low cloud at SFO, storms and wind at ORD?

Also fill in the ORD/SFO numbers in the slide 3 table: flights, hours, runway ends, over-capacity rate.

### 3. Modeling → `src/modeling/`
- **Our model:** gradient boosting (XGBoost or LightGBM), one per airport and horizon.
- **Baselines:** at least 3 (the professor requires this). Logistic regression and random forest are already on the slides. "Persistence" (predict that the next hour matches the current one) is worth including, because it's surprisingly strong.
- **Metrics:** PR-AUC is the main one, since only ~16% of hours are positive. Add ROC-AUC, F1 or whatever else helps.
- **Ablation:** retrain without the weather features, without the runway-wind features, and so on, to show what each group contributes.
- **Optional:** score only the "new disruption" hours (airport fine right now), and a transfer test (train on one airport, test on another).

### 4. Slides
Fill in slides 3, 4, 7 and 8, plus the `[X]`s and the lessons/limitations on slide 9. The speaker notes already have a draft story for each slide; change it to match what you actually find. Keep the design minimal.

## A few rules that matter

- **Never use `diag_` or `meta_` columns as features.** They contain the answer.
- **Filter to active rows** (`meta_active == 1`, or `meta_active_h3` / `meta_active_h6` for those horizons). Overnight hours with no flights are trivially "fine".
- **Train on `meta_split == "train"`** (2023–2025). Touch the 2026 test set **once**, at the end. Tune on 2024/2025 instead.
- The `wxnext_` / `wxh3_` / `wxh6_` columns are *actual* future weather, so they work as a "perfect forecast" upper bound only. Keep them out of the main model.
- Missing values are NaN on purpose. Boosting handles them; logistic regression needs imputation.

Questions → ask Dylan.
