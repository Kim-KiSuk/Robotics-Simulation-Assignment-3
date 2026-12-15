#!/usr/bin/env bash
# Course CLI. Use the pinned evaluator and pass through the caller's seeds and horizons.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
model=""
args=("$@")
out=""
while (( $# )); do
    case "$1" in
        --policy-path) model="${2:?missing pretrained_model directory}"; shift 2 ;;
        --output) out="${2:?missing output directory}"; shift 2 ;;
        *) shift ;;
    esac
done
[[ -n "$model" && -n "$out" ]] || { echo "Usage: $0 --policy-path MODEL --output DIR --n-action-steps 50" >&2; exit 2; }
python "$root/vla_lab/runtime.py" "$model"
source "$root/scripts/env.sh"
mkdir -p "$out"
"$lab/run_python.sh" "$lab/vla_lab/scripts/vram_monitor.py" --out "$out/vram-$(date +%Y%m%d-%H%M%S).csv" -- \
    "$lab/vla_lab/eval_smolvla.sh" "${args[@]}"
"$lab/run_python.sh" "$lab/vla_lab/scripts/failure_analysis.py" --eval "$out"
