# Fourth round (29 to 30 Nov 2026)

Aim: every reply to the 313 benchmark questions is right or a right refusal, the same every time, with nothing written into code to get there.

What was done
- Seven Claude checkers recomputed all 313 replies from the CSV files without seeing the system (`check-313/chunk*.json`, `verdicts-all.json`): 138 right, 85 right refusals, 86 partly right, 4 wrongly refused, 0 wrong.
- Every partly right or wrongly refused reply was fixed in a layer, never in code that knows a question: new general metrics in the semantic layer (`metrics_def.py`), learned entries (`knowledge-layer/learned.json`) and readings (`knowledge-layer/readings.json`). A reading is a plain statement of what the figures show, added to a reply that answered. A test (`readings_check.py`) fails if a reading contains a number the reply does not print.
- The changed replies were checked again, round after round (`r2` to `r9`), until each reply's last checked wording is the current one and its verdict is right or a right refusal.
- Three runs (hash seeds 1, 2 and 3 with shuffled rows) give the same hash on all 837 replies (`runs/y1.json` to `y3.json`).

Result: 213 right, 98 right refusals, 2 wrongly refused (Q002 and Q299, which want a lost-sales estimate; extending the labelled estimate to them is Vinayak's decision), 0 wrong. `check-313/final-verdicts-all.json` holds the last verdict of each question.
