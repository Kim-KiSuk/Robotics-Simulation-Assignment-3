#!/usr/bin/env bash
# Compatibility with existing positional commands. The course entry point takes named flags.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
model="$(realpath "${1:-$repo/models/pretrained_model}")"
out="$(realpath -m "${2:-$repo/runs/eval-submission}")"
shift "$(( $# < 2 ? $# : 2 ))"
[[ -s "$model/model.safetensors" ]] || { echo "Missing model in $model" >&2; exit 1; }
exec "$repo/vla_lab/eval_smolvla.sh" --policy-path "$model" --output "$out" \
    --n-action-steps 50 --episodes 50 --resume "$@"
