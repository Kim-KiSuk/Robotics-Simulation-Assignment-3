#!/usr/bin/env bash
# Prepare isolated checkouts. Never modify the source repositories.
set -euo pipefail
cd "$(dirname "$0")/.."
base="$PWD"
mkdir -p .work
prepare() {
    local name="$1" source="$2" commit="$3" patch="$4"
    local dir="$base/.work/$name"
    if [[ ! -d "$dir/.git" ]]; then
        git clone --quiet --no-checkout "$source" "$dir"
        git -C "$dir" checkout --quiet --detach "$commit"
    fi
    [[ "$(git -C "$dir" rev-parse HEAD)" == "$commit" ]] || { echo "Wrong revision in $dir" >&2; exit 1; }
    if git -C "$dir" apply --reverse --check "$base/patches/$patch.patch" 2>/dev/null; then
        echo "$name already patched"
    else
        git -C "$dir" apply --check "$base/patches/$patch.patch"
        git -C "$dir" apply "$base/patches/$patch.patch"
    fi
}
prepare lightwheel_rby1_transfer "${LIGHTWHEEL_SOURCE:-https://github.com/cailab-hy/lightwheel_rby1_transfer.git}" 6e869d5c95341c740e38fa8bebcc658bfaa6c64f lightwheel
prepare lerobot "${LEROBOT_SOURCE:-https://github.com/huggingface/lerobot.git}" 0b067df57d21d3a02d6c511f1609172fa39ac29b lerobot
