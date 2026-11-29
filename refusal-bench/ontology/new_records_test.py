"""New records, same steps: a copy of the 21 record files with every row dated 28 June removed (the records as if they ended on 27 June),
then the whole answer path twice on that copy. Stored plans should run on the new records (not be blocked) and the two runs should match.
    python3 new_records_test.py /tmp/newrecords [out_dir]   -> out_dir (default results/answer-by-meaning)/new-records.json and new-records-run-1/2.json"""
import csv
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import resolver as R

OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / "results" / "answer-by-meaning"
OUT.mkdir(parents=True, exist_ok=True)
dest = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/newrecords")
shutil.rmtree(dest, ignore_errors=True)
shutil.copytree(R.DATA, dest)
removed = 0
for stem, T in R.onto().tables.items():
    if not T["date"]:
        continue
    p = dest / f"{stem}.csv"
    rows = list(csv.DictReader(open(p)))
    keep = [r for r in rows if not (r[T["date"]] or "").startswith("2026-06-28")]
    removed += len(rows) - len(keep)
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(keep)
json.dump(dict(rows_removed=removed, how="every row whose date column starts with 2026-06-28 removed from a copy of the 21 record files"), open(OUT / "new-records.json", "w"), indent=1)
for i in (1, 2):
    subprocess.run([sys.executable, str(HERE / "deterministic_eval.py"), str(OUT / f"new-records-run-{i}.json")], check=True,
                   env={**os.environ, "STORE_DATA_DIR": str(dest), "PYTHONHASHSEED": str(i)})
print("rows removed:", removed)
