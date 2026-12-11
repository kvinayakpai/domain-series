"""Copy each batch's replies.json from the run folders into the results folder as batch<b>.replies.json.

    python3 -I harness/collect.py <results root>
"""
import json, shutil, sys
from pathlib import Path
for keyf in sorted(Path(sys.argv[1]).glob("*__*__rep*/key.json")):
    for b, batch in enumerate(json.loads(keyf.read_text())["batches"], 1):
        src = Path(batch["folder"]) / "replies.json"
        if src.exists():
            shutil.copy(src, keyf.parent / f"batch{b}.replies.json")
        else:
            print("missing", src)
