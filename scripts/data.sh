#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
cd "$lab"
data="${RBY1_DATASETS_ROOT:-$HOME/datasets}/vla_lab"
dirs=()
for i in {1..10}; do
    out="$data/T$i/oracle"
    [[ ! -e "$out" && ! -e "${out}_raw" ]] || { echo "Use a fresh RBY1_DATASETS_ROOT" >&2; exit 1; }
    ./vla_lab/collect_oracle.sh --task "T$i" --num-demos 50 --seed-start 0 --max-attempts 10000 --output "$out"
    ./export_dataset.sh --output "$out" --format rby1 --validate
    dirs+=("$out")
done
./run_python.sh vla_lab/scripts/merge_datasets.py --inputs "${dirs[@]}" --output "$data/merged/RBY1-T1-T10-Oracle"
