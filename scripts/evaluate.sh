#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
model="$(realpath "${1:-$repo/models/pretrained_model}")"
out="$(realpath -m "${2:-$repo/runs/eval-submission}")"
shift "$(( $# < 2 ? $# : 2 ))"
[[ -s "$model/model.safetensors" ]] || { echo "Missing model in $model" >&2; exit 1; }
mkdir -p "$out"
cd "$lab"
./run_python.sh vla_lab/scripts/vram_monitor.py --out "$out/vram-$(date +%Y%m%d-%H%M%S).csv" -- \
    ./vla_lab/eval_smolvla.sh --policy-path "$model" --output "$out" --n-action-steps 50 --episodes 50 --resume "$@"
./run_python.sh vla_lab/scripts/failure_analysis.py --eval "$out"
