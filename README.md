# AIRcap: predicting hourly airport over-capacity from public data

This project predicts, for one airport-hour at a time, whether an airport will be **over capacity 1, 3 or 6 hours ahead**. It covers **Newark (EWR), Chicago O'Hare (ORD) and San Francisco (SFO)** from January 2023 to September 2026, and uses three public sources:
- BTS Reporting Carrier On-Time Performance flight data
- NOAA GHCNh hourly station weather
- FAA NASR runway data

An hour is over capacity when at least 25% of its scheduled arrivals are delayed 15+ minutes by airspace (NAS) or weather causes, or at least 3 flights are cancelled for those reasons. We train on 2023–2025 and test once on January–September 2026.

## Layout

```
src/
  config.ipynb   shared settings, loaded by every notebook with %run ../config.ipynb
  data/          dataset pipeline (01–06, run in order)
  eda/           dataset summary, exploratory analysis, report figures for Section 4
  modeling/      models, ablations, transfer test, feature importance
reports/
  dataset.md     column reference for the modeling dataset
  results/       CSVs behind every number in the report
  figures/       figures (figures/paper/ = PDFs used in the report)
reference/       GHCNh documentation
```

## Setup

Tested with Python 3.15 (see `pyproject.toml`).

**macOS / Linux**
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell)**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

(`uv venv` and `uv pip install -r requirements.txt` work too.)

### Data you have to add by hand
Put the NASR 28-day subscription files `APT_BASE.csv`, `APT_RWY.csv` and `APT_RWY_END.csv` in `data/raw/nasr/`. They're in the "Airports and Other Landing Facilities (APT)" CSV zip on any cycle page of the [FAA NASR subscription](https://www.faa.gov/air_traffic/flight_info/aeronav/aero_data/NASR_Subscription/). We used the cycle effective 2026-10-29.

Everything else is downloaded by `src/data/01_download_bts.ipynb`: about 1.2 GB of BTS files (45 months, kept as ~0.7 GB of parquet) and one GHCNh station history per airport (several hundred MB each). The `data/` folder is in `.gitignore`, so no data is committed.

## Reproducing everything

Run the notebooks in this order, top to bottom, from VS Code or Jupyter. On macOS / Linux (or Git Bash on Windows), `./run_pipeline.sh` runs all of them in order and saves their outputs.

| Step | Notebook | What it makes |
|---|---|---|
| 1 | `src/data/01_download_bts` | Downloads BTS months into `data/raw/bts/` and GHCNh station files into `data/raw/ghcnh/`. Rerunnable; skips what's already there |
| 2 | `src/data/02_nasr` | Runway ends (true heading, ILS) and airport time zones from the NASR CSVs |
| 3 | `src/data/03_weather` | GHCNh → quality-controlled hourly UTC weather, flight category, present-weather flags |
| 4 | `src/data/04_flights` | BTS flights → UTC event times → hourly demand, runway throughput, backlog, delays |
| 5 | `src/data/05_runway_wind` | Crosswind/headwind per runway end → usable runway counts per hour |
| 6 | `src/data/06_build_dataset` | Joins everything, builds the 1/3/6-hour labels, runs the leakage check → `data/processed/{APT}_hourly.parquet` |
| 7 | `src/eda/00_dataset_summary` | Dataset statistics, label check, streaks, conditions → `reports/results/dataset_summary/` |
| 8 | `src/eda/01_eda` | Weather effects, timing and streaks (training years) → `reports/figures/eda_*.png` |
| 9 | `src/eda/02_report_figures` | The three Section 4 figures → `reports/figures/paper/data_*.pdf`, plus every number quoted in Section 4 |
| 10 | `src/modeling/01_models` | (10–20 min) All models, ablations, transfer test and feature importance on the 2026 test period → `reports/results/test/` and `reports/figures/*_test.png` |

`01_models` has an `EVAL` switch at the top. It is set to `"test"` (train 2023–2025, score Jan–Sep 2026), which produced every result in the report. `"val"` trains on 2023–2024 and scores 2025; we used it only while developing.

## Where each part of the report comes from

| Report | Made by | From |
|---|---|---|
| Table 2 (dataset statistics) | `paper/scripts/make_eval_floats.py` | `reports/results/dataset_summary/slide3_table.csv` (step 7) |
| Figures 1–3 (Section 4) | `src/eda/02_report_figures.ipynb` (step 9) | `data/processed/` |
| Numbers in Section 4 | steps 7–9 | `data/processed/` |
| Table 3, Figure 5 (main results, lift) | `paper/scripts/make_eval_floats.py` | `reports/results/test/main_results.csv`, `lift_*.csv` (step 10) |
| Figure 6, Table 4 (ablations) | `paper/scripts/make_eval_floats.py` | `reports/results/test/ablations.csv` (step 10) |
| Figure 7 (transfer) | `paper/scripts/make_eval_floats.py` | `reports/results/test/transfer.csv` (step 10) |
| Figure 8 (feature importance) | `paper/scripts/make_eval_floats.py` | `reports/results/test/feature_importance.csv` (step 10) |

All models use random seed 0. Each result comes from a single run; a rerun with a different XGBoost version can pick different tuning settings and move single PR-AUC values by a few percent.

## Output columns
Full column reference: [reports/dataset.md](reports/dataset.md).
- `feat_*`: model inputs known at the end of hour t, plus the future schedule (published in advance)
- `wxnext_*`, `wxh3_*`, `wxh6_*`: observed weather at t+1 / t+3 / t+6, a stand-in for a perfect forecast. Used only in the perfect-forecast ablation
- `label_over_capacity_next`, `label_over_capacity_h3`, `label_over_capacity_h6`: the targets
- `diag_next_*`: the label's ingredients and alternative thresholds. Never used as features
- `meta_*`: airport, time, train/test split (train ≤ 2025-12), `meta_active` / `meta_active_h3` / `meta_active_h6` (flights scheduled at the target hour)

## Settings and adding an airport
Study airports, months, IATA→FAA codes, wind limits and label thresholds are in `src/config.ipynb`. To add an airport, add its IATA code and GHCNh station ID to `STUDY_AIRPORTS`, then rerun the steps above.
