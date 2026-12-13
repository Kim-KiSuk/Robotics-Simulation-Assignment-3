#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
cd "$lab"
name="${1:?baseline | vision | tcp | final}"
case "$name" in
    baseline|tcp) tune=false; freeze=true; cap=7 ;;
    vision|final) tune=true; freeze=false; cap=12 ;;
    *) exit 2 ;;
esac
export VLA_DATASET_ROOT="${VLA_DATASET_ROOT:-${RBY1_DATASETS_ROOT:-$HOME/datasets}/vla_lab/merged/RBY1-T1-T10-Oracle}"
./run_python.sh -c 'import json,sys; a=json.load(open(sys.argv[1])); assert [a[k] for k in ("total_episodes","total_tasks","fps")]==[500,10,15]' "$VLA_DATASET_ROOT/meta/info.json"
args=(--policy.freeze_vision_encoder="$freeze" --policy.train_expert_only=true --policy.tune_full_vision_encoder="$tune")
if [[ "$name" == tcp || "$name" == final ]]; then
    geom="$(./run_python.sh vla_lab/scripts/tcp_policy_config.py --action-loss "$VLA_DATASET_ROOT")"
    args+=(--policy.action_tcp_loss="$geom")
fi
mkdir -p "$repo/runs/logs"
./run_python.sh vla_lab/scripts/vram_monitor.py --out "$repo/runs/logs/train-$name.csv" -- \
    ./vla_lab/train_smolvla.sh --max-vram-gb "$cap" --output_dir="$repo/runs/$name" "${args[@]}"
