#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ENV_NAME="${ENV_NAME:-pet}"
mamba run -n "$ENV_NAME" ruff check .
mamba run -n "$ENV_NAME" ruff format --check src scripts tests
mamba run -n "$ENV_NAME" python -m pytest -q
