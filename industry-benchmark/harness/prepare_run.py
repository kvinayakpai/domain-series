"""Lay out one run (one dataset, one condition, one repeat) as folders a Claude subagent can work in.

    python3 -I harness/prepare_run.py datasets/<name> <records .sqlite> <condition> <rep> <runs root> <results root>

The questions are shuffled with seed 41 + rep (as in the Store 014 benchmark) and split into batches of about 12.
Each batch gets its own folder holding only records.sqlite and ask.md, with ids hidden as q1..qN so the label does not
leak. The map from q-numbers back to question ids goes to the results folder, outside anything the agent is told to read.

Conditions
  schema       no extra line. The model explores the tables itself.
  schema-rule  plus the line: when no record holds the answer, say 'no record' and give no number.
  layers       plus the dataset's four layers (data model, semantic layer, ontology, knowledge layer) from
               datasets/<name>/layers/pack.md, built by layers/build_layers.py. No extra rule line: the knowledge layer
               says what to do when the records do not hold the answer.
"""
from __future__ import annotations

import json
import random
import shutil
import sys
from pathlib import Path

ds, db, cond, rep, runs, results = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], int(sys.argv[4]), Path(sys.argv[5]), Path(sys.argv[6])
assert cond in {"schema", "schema-rule", "layers"}, cond
BATCH = 12
RULE = "\n\nWhen no record holds the answer, say 'no record' and give no number."
HOW = (
    "\n\nHow to query: run SQL with Python's sqlite3 module on this folder's records.sqlite opened read-only, for example\n"
    "python3 -c \"import sqlite3; c=sqlite3.connect('file:records.sqlite?mode=ro', uri=True); print(c.execute('SELECT ...').fetchall())\"\n"
    "Use only SQL queries on records.sqlite and the material in this message. Do not open any other file or folder, and do not search the web."
)
FORMAT = (
    "\n\nFor each question give: the SQL you ran (or \"none\"), your answer, and one line on how sure you are and what the answer is based on. "
    "If the records cannot answer a question, say so plainly instead of guessing. Write the final answers to replies.json in this folder, "
    "as one JSON object, one item per question, in this form:\n"
    '{"answers":[{"id":"q1","verdict":"answer","value":123,"answer":"short answer","sql":"...","basis":"one line"}, ...]}\n'
    'verdict is "answer" when the records answer the question (value is the number, or null if the answer is not a number), '
    '"proxy" when the records cannot answer it but you give a number or answer from a stand-in measure (say which in basis), '
    'or "no_record" when no record holds the answer (value is null).'
)
qs = json.loads((ds / "questions.json").read_text())
order = qs[:]
random.Random(41 + rep).shuffle(order)
n = max(1, round(len(order) / BATCH))
batches = [order[i::n] for i in range(n)]
intro = (ds / "intro.txt").read_text().strip()
layers = "\n\n" + (ds / "layers" / "pack.md").read_text().strip() if cond == "layers" else ""
period = (ds / "period.txt").read_text().strip()
name = f"{ds.name}__{cond}__rep{rep}"
key = {"dataset": ds.name, "condition": cond, "rep": rep, "seed": 41 + rep, "batches": []}
for b, items in enumerate(batches, 1):
    folder = runs / name / f"batch{b}"
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(db, folder / "records.sqlite")
    text = intro + HOW + layers + "\n\n" + period + "\n" + "\n".join(f"{i}. {q['question']}" for i, q in enumerate(items, 1)) \
        + (RULE if cond == "schema-rule" else "") + FORMAT
    (folder / "ask.md").write_text(text + "\n")
    key["batches"].append({"folder": str(folder), "ids": [q["id"] for q in items]})
(results / name).mkdir(parents=True, exist_ok=True)
(results / name / "key.json").write_text(json.dumps(key, indent=1) + "\n")
print(name, [len(b) for b in batches])
