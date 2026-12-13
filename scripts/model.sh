#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p models
cd models
file=rby1-smolvla-025000.tar
if [[ ! -f "$file" ]]; then
    curl -fL --retry 3 "https://github.com/Kim-KiSuk/Robotics-Simulation-Assignment-3/releases/download/v1.0/$file" -o "$file.part"
    mv "$file.part" "$file"
fi
sha256sum -c ../submission/SHA256SUMS
tar -xf "$file"
