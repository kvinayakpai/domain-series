"""Compute the truth of every A question from the records, and write questions.json next to questions.src.json.

    python3 -I harness/fill_truth.py datasets/<name> <records .sqlite>

A questions carry their truth_sql, so anyone can check a truth by running it. Counts are exact; sums carry a tolerance
of 0.5% (at least 1), because the source quantities have float noise such as 342.0000000000001.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ds = Path(sys.argv[1])
con = sqlite3.connect(f"file:{sys.argv[2]}?mode=ro", uri=True)
qs = json.loads((ds / "questions.src.json").read_text())
for q in qs:
    if q["label"] != "A":
        continue
    (v,) = con.execute(q["truth_sql"]).fetchone()
    assert v is not None, q["id"]
    q["truth"] = round(float(v), 4)
    pct = q.pop("tolerance_pct", 0)
    q["tolerance"] = max(1.0, abs(q["truth"]) * pct / 100) if pct else q.pop("tolerance", 0)
(ds / "questions.json").write_text(json.dumps(qs, indent=1, ensure_ascii=False) + "\n")
print(ds.name, {l: sum(q["label"] == l for q in qs) for l in "ANP"})
for q in qs:
    if q["label"] == "A":
        print(" ", q["id"], q["truth"], "+/-", q["tolerance"], "|", q["question"][:80])
