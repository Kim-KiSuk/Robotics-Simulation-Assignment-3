#!/usr/bin/env bash
# Course CLI. Use the pinned evaluator and pass through the caller's seeds and horizons.
set -euo pipefail
source "$(dirname "$0")/../scripts/env.sh"
args=("$@")
out=""
while (( $# )); do
    case "$1" in
        --output) out="${2:?missing output directory}"; shift 2 ;;
        *) shift ;;
    esac
done
[[ -n "$out" ]] || { echo "Usage: $0 --policy-path MODEL --output DIR --n-action-steps 50" >&2; exit 2; }
mkdir -p "$out"
"$lab/run_python.sh" "$lab/vla_lab/scripts/vram_monitor.py" --out "$out/vram-$(date +%Y%m%d-%H%M%S).csv" -- \
    "$lab/vla_lab/eval_smolvla.sh" "${args[@]}"
"$lab/run_python.sh" "$lab/vla_lab/scripts/failure_analysis.py" --eval "$out"
