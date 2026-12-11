#!/usr/bin/env bash
# NOT RUN YET: the machine this benchmark was built on could not reach zenodo.org.
# Real heavy-clay brick line OEE per shift and downtime events, Sep to Dec 2025, CC BY 4.0, Zenodo record 17855209.
set -euo pipefail
DEST="${1:-raw/clay-oee}"; mkdir -p "$DEST"
curl -fsSL https://zenodo.org/api/records/17855209 -o "$DEST/record.json"
python3 -I -c "import json,sys; [print(f['links']['self'], f['key']) for f in json.load(open(sys.argv[1]))['files']]" "$DEST/record.json" |
while read -r url key; do curl -fL -o "$DEST/$key" "$url"; done
