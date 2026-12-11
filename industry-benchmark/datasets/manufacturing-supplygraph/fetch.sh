#!/usr/bin/env bash
# Fetch SupplyGraph (Wasi, Islam and Akib, 2024, arXiv 2401.15299) from its home on GitHub. About 3 MB.
# Licence is unclear: the repo carries LGPL-2.1, the paper and Kaggle page are reported as CC BY-NC-SA 4.0.
# So the raw files are not committed here; fetch them and build locally.
set -euo pipefail
DEST="${1:-raw/SupplyGraph}"
git clone --depth 1 https://github.com/CIOL-SUST/SupplyGraph "$DEST"
git -C "$DEST" rev-parse HEAD > "$(dirname "$DEST")/SupplyGraph.commit"
