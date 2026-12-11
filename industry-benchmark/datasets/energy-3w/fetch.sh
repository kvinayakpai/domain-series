#!/usr/bin/env bash
# Fetch only the real well instances (WELL-*) of the Petrobras 3W dataset v2.0.0 from its home on GitHub.
# Data files: CC BY 4.0 (dataset/LICENSE-CC-BY in the 3W repo). Roughly 700 MB.
set -euo pipefail
DEST="${1:-raw/3W}"
git clone --depth 1 --filter=blob:none --no-checkout https://github.com/petrobras/3W "$DEST"
cd "$DEST"
git sparse-checkout init --no-cone
printf '/dataset/*/WELL-*\n/dataset/LICENSE-CC-BY\n/dataset/dataset.ini\n' > .git/info/sparse-checkout
git checkout HEAD -- .
git rev-parse HEAD > ../3W.commit
