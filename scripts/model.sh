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
sha256=097c70df5c35c1062c397efc62d7d382b4572f54d0992f2b5090f095ed019a6c
printf '%s  %s\n' "$sha256" "$file" | sha256sum -c -
tar -xf "$file"
