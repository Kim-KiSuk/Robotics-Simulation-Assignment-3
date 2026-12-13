#!/usr/bin/env bash
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
lab="$repo/.work/lightwheel_rby1_transfer"
export RBY1_REPOS_ROOT="${RBY1_REPOS_ROOT:-$HOME}"
export RBY1_LEROBOT_ROOT="$repo/.work/lerobot"
export PYTHONPATH="$RBY1_LEROBOT_ROOT/src:$lab/vla_lab/scripts${PYTHONPATH:+:$PYTHONPATH}"
[[ -f "$lab/vla_lab/scripts/tcp_policy_config.py" && -d "$RBY1_LEROBOT_ROOT/src" ]] || { echo "Run ./scripts/setup.sh first" >&2; exit 1; }
