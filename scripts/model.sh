#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
git lfs pull --include="pretrained_model/model.safetensors"
