#!/usr/bin/env bash
# NOT RUN YET: the machine this benchmark was built on could not reach www.eia.gov.
# EIA-930 hourly balance files (demand, day-ahead demand forecast, net generation, total interchange per balancing
# authority). US government data, public domain. Six-month files, about 100 MB each.
set -euo pipefail
DEST="${1:-raw/eia930}"; mkdir -p "$DEST"
for half in 2025_Jan_Jun 2025_Jul_Dec; do
  curl -fL -o "$DEST/EIA930_BALANCE_${half}.csv" "https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_${half}.csv"
done
