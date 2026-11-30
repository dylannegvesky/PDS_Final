#!/usr/bin/env bash
# Run the data pipeline (src/data/01–06) top to bottom, then the dataset overview.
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
run src/eda/00_dataset_overview.ipynb
echo "Done. Datasets are in data/processed/; open src/eda/00_dataset_overview.ipynb for the summary."
