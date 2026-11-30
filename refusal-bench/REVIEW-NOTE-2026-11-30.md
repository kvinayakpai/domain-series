# Store 014 conversational layer: review note (30 Nov 2026)

For: a person who owns Store 014's numbers and can approve what the layer says.
Status: everything is on main. This note says what was checked, what the result is, what changed in the last check, and what only a person can decide.

## 1. What the system does
A question is answered in this order, and the model never writes an answer:
1. Schema / data model (the recorded columns).
2. Ontology and semantic layer (138 metrics with fixed definitions).
3. Knowledge layer (learned entries, readings, gap list, rules).
4. If none of these can answer, a polite refusal that says what is not recorded.

Anything learned from a run goes into the knowledge layer, not into code. Nothing in the code knows a question.

## 2. Result today
- **Same answer every time.** Three runs with different hash seeds and shuffled rows give one hash on all 837 replies (hash 13d30e40dc9d4f04 before the last two wording fixes, cc63463f83f19c21 after). The 313 benchmark questions give 228 answers and 85 refusals; across all question sets, 466 answers and 371 refusals.
- **Accuracy (independent checkers recompute from the CSVs without seeing the code).** Last full check of all 313: 213 right, 98 right refusals, 2 wrongly refused (Q002, Q299), 0 wrong.
- **Fresh check after the 30 Nov approvals review (this round).** 27 benchmark replies had changed since that full check, and none turned from an answer into a refusal or the reverse. All 27 were rechecked by a new blind checker: 18 right, 7 right refusals, 2 partly right, 0 wrong, 0 wrongly refused.
- **The 2 partly-right replies were fixed (wording only, in the readings layer):**
  - Q090 said the 26 June audit found the shelf empty "while the book showed 63". The store's count at 09:00 that day had already corrected the book to 0, two hours before the 11:00 audit. The reply now says the book showed 63 on 23 to 25 June, was corrected to 0 at 09:00 on 26 June, and the 11:00 audit found the shelf empty.
  - Q305 said "No record names a theft, but theft is not something these records could show. That is the best fit for the empty spell from 23 June." "That" read as if theft were the best fit. It now says the wrong product on the pallet is the best fit and that it does not explain the earlier spell.
- **These two fixes have not been rechecked by an independent checker.** I confirmed the new wording is printed in both replies, that every number in a reading appears in its reply (readings check: 53 readings, 0 failing), that 228 stored plans are re-stamped with none changed, and that all tests pass. A person or a fresh checker should read the two new sentences.
- **The one thing the checkers disagree with the answer key on** is the lost-sales figure, see item A.

## 3. Decisions only a person can make
**A. Lost sales of 5 kg atta (Q002, Q299, and the ballpark in Q280).**
- Today Q002 and Q299 are refused politely. Q280, which asks for a ballpark, gets a labelled estimate from the metric `missed_sales_at_normal_rate`: about 159 bags (91.9 trading hours with no sale at the usual 1.73 an hour; the checker confirmed that arithmetic).
- The data generator's answer key (never used by the system) says 72 bags and about 51 empty hours. The estimate is about twice that, because it counts hours before the shelf was empty and uses the average hourly rate.
- Earlier blind checkers called the refusals "wrongly refused" and put the loss at 140 to 150 bags or more, so the checkers and the key disagree. This is why a person must decide.
- Options: (a) keep the refusal for Q002 and Q299 and keep the ballpark only when asked; (b) tighten the method (for example count only long no-sale stretches that a shelf audit found empty, and show a range) and let Q002, Q299 and Q280 use it.

**B. Rules chosen here.** Both were approved on 30 Nov 2026: 20 times the usual gap (a rule of thumb for fast-moving staples) and the 7-day rule for matching warehouse and store corrections.

**C. Reviewing the replies themselves.** The checkers are not the owner of the store's numbers.
- 228 stored plans: 144 reviewed; 84 changed after the review and wait for a person (`python3 refusal-bench/ontology/plan_cache.py review "<question>" "<name>"`).
- 65 learned entries: 14 reviewed. 53 readings: none reviewed (Q090 and Q305 are two of them).
- 138 metrics: 120 are "proposed here from the recorded columns (owner to confirm)"; 18 come from the ontology.
- Gap list (questions the records cannot answer): tested only on the benchmark questions. Please read it for questions the benchmark does not cover.

**D. Outside this layer.** LinkedIn slips: the site mirrors LinkedIn, so those edits start there (list in the project doc `linkedin-sync-slips-2026-11-29`).

## 4. Limits to state plainly
- The benchmark is 313 questions plus 524 more in other sets. "Right" means right on those, as recomputed by Claude checkers, not by the store's owner.
- Q002 and Q299 are not answered. Everything else on the benchmark is answered correctly or refused correctly.
- Wording fixes in the readings layer mean the system's replies match what checkers verified, but a person has not approved readings yet.

## 5. Where things are
- `refusal-bench/HUMAN-APPROVALS.md`: the short list of approvals.
- `refusal-bench/results/knowledge-fix-13/`: README, all checker verdicts (`check-313/`, `check-after-93/`), run files (`runs/y1-3`, `runs/z1-3`).
- `refusal-bench/knowledge-layer/`: learned entries, readings, gap list.
- `refusal-bench/ontology/metrics_def.py`: the metrics.
