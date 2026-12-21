#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ENV_NAME="${ENV_NAME:-pet}"
export PYTHONPATH=src
EXAMPLE=examples/synthetic_assay
OUT="${OUT:-results/synthetic_assay}"

mamba run -n "$ENV_NAME" python scripts/make_synthetic_example.py --out "$EXAMPLE"
mamba run -n "$ENV_NAME" python -m enzyme_assay validate \
  --readings "$EXAMPLE/readings.csv" --layout "$EXAMPLE/layout.csv" --config "$EXAMPLE/experiment.yaml"
rm -rf "$OUT"
mamba run -n "$ENV_NAME" python -m enzyme_assay run \
  --readings "$EXAMPLE/readings.csv" --layout "$EXAMPLE/layout.csv" --config "$EXAMPLE/experiment.yaml" \
  --out "$OUT"
