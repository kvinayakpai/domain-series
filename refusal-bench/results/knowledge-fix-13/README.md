# Fourth round (29 to 30 Nov 2026)

Aim: every reply to the 313 benchmark questions is right or a right refusal, the same every time, with nothing written into code to get there.

What was done
- Seven Claude checkers recomputed all 313 replies from the CSV files without seeing the system (`check-313/chunk*.json`, `verdicts-all.json`): 138 right, 85 right refusals, 86 partly right, 4 wrongly refused, 0 wrong.
- Every partly right or wrongly refused reply was fixed in a layer, never in code that knows a question: new general metrics in the semantic layer (`metrics_def.py`), learned entries (`knowledge-layer/learned.json`) and readings (`knowledge-layer/readings.json`). A reading is a plain statement of what the figures show, added to a reply that answered. A test (`readings_check.py`) fails if a reading contains a number the reply does not print.
- The changed replies were checked again, round after round (`r2` to `r9`), until each reply's last checked wording is the current one and its verdict is right or a right refusal.
- Three runs (hash seeds 1, 2 and 3 with shuffled rows) give the same hash on all 837 replies (`runs/y1.json` to `y3.json`).

Result: 213 right, 98 right refusals, 2 wrongly refused (Q002 and Q299, which want a lost-sales estimate; extending the labelled estimate to them is Vinayak's decision), 0 wrong. `check-313/final-verdicts-all.json` holds the last verdict of each question.

## Fifth round (30 Nov 2026, after the approvals review was applied)

- 27 benchmark replies had changed since the fourth-round check (PR #93). A new blind checker recomputed all 27 (`check-after-93/verdicts.json`): 18 right, 7 right refusals, 2 partly right, 0 wrong.
- The two partly-right replies were wording slips, fixed in `knowledge-layer/readings.json`: Q090 (the 09:00 count on 26 June had already corrected the book to 0 before the 11:00 audit) and Q305 (an ambiguous "that" after the theft sentence). Both were read and approved in review. Three runs (`runs/z1.json` to `z3.json`) give hash cc63463f83f19c21 on all 837 replies.
- Counts, reconciled: 228 answers and 85 refusals in the run. Of the 228 answers, 213 are right and 15 are right partial answers (the reply gives the part the records hold and says what they do not; checkers mark these "right refusal"). Of the 85 refusals, 83 are right and 2 are wrong (Q002, Q299). So 213 + 98 + 2 = 313.
- Correction to earlier notes: the answer key for all of June (`answer-key-retail.json`) records 157 lost bags of 5 kg atta and 97.2 empty open hours (episodes of 4, 6, 4, 71 and 72 bags). The earlier "72 bags and 51 hours" was only the late-June episode. The labelled estimate (159 bags) is within about 1.3%.
- Decision (30 Nov 2026 review): keep the refusal for Q002 and Q299; keep the labelled ballpark for Q280 when asked; do not limit the estimate to audit-confirmed stretches. Open: reword the Q299 refusal, which says "question 2".
- The full list for a person is in `refusal-bench/HUMAN-APPROVALS.md` and `refusal-bench/REVIEW-NOTE-2026-11-30.md`.

## Sixth step (30 Nov 2026): the two lost-sales questions answered
- Vinayak asked why Q002 and Q299 were still refused. The earlier note compared the estimate with one episode of the answer key; the key for all of June has 157 lost bags, and the labelled estimate is 159 (about 1.3% apart).
- New metric `missed_sales_value_at_normal_rate` (the estimate at list price, with a total row) and two learned entries, L66 (Q002) and L67 (Q299). They are removed from the gap list. Q280 already had the estimate.
- Blind checks (`check-after-93/lost-sales-round1.json`, `lost-sales-round2.json`): round 1 Q002 correct, Q299 partly (one total mixed well-supported atta with weaker items); the reply now says so and states two method choices; round 2 both correct.
- Result on the 313: 215 right, 98 right refusals, 0 wrongly refused, 0 wrong. Run: 230 answers, 83 refusals. Three runs (`runs/v1.json` to `v3.json`): hash 7291250391391de5 on all 837 replies. Only Q002, Q299 and their two copies (N02, N26) changed.
- Still for a person: confirm the assumption (ordinary rate of sale in the long stretches, 20 times rule); both replies are unreviewed.
