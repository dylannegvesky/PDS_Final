#!/usr/bin/env bash
# Reproduce everything: the data pipeline (src/data/01–06), the dataset summary and EDA,
# the Section 4 report figures, and the models (src/modeling/01_models, EVAL = "test").
# Each notebook is executed in place, so its outputs are saved for review.
# Usage (from the repo root, with the virtual environment active):  ./run_pipeline.sh
set -euo pipefail
cd "$(dirname "$0")"

run() {
  echo "=== $1  ($(date +%H:%M:%S))"
  python -m jupyter nbconvert --to notebook --execute --inplace \
    --ExecutePreprocessor.timeout=-1 "$1"
}

for nb in src/data/0[1-6]_*.ipynb; do
  run "$nb"
done
run src/eda/00_dataset_summary.ipynb
run src/eda/01_eda.ipynb
run src/eda/02_report_figures.ipynb
run src/modeling/01_models.ipynb
echo "Done. Datasets are in data/processed/, results in reports/results/, figures in reports/figures/."
