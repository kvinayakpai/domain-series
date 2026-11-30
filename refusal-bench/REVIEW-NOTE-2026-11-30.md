# Store 014 conversational layer: review note (30 Nov 2026)

For: a person who owns Store 014's numbers and can approve what the layer says.
Status: everything is on main. This note says what was checked, what the result is, what changed in the last check, and what only a person can decide.

## 1. What the system does
A question is answered in this order, and the model never writes an answer:
1. Schema / data model (the recorded columns).
2. Ontology and semantic layer (139 metrics with fixed definitions).
3. Knowledge layer (learned entries, readings, gap list, rules).
4. If none of these can answer, a polite refusal that says what is not recorded.

Anything learned from a run goes into the knowledge layer, not into code. Nothing in the code knows a question.

## 2. Result today
- **Same answer every time.** Three runs with different hash seeds and shuffled rows give one hash on all 837 replies (hash 7291250391391de5 after the lost-sales fix; earlier 13d30e40dc9d4f04 and cc63463f83f19c21). The 313 benchmark questions give 230 answers and 83 refusals. How this lines up with the checker's marks below: of the 230 answers, 215 are right and 15 are right partial answers, where the reply gives the part the records hold and says what they do not hold (checkers mark these "right refusal"). All 83 refusals are right. So 215 right + 98 right refusals (83 plain + 15 partial) = 313, none wrongly refused. The run's answer/refusal split and the checkers' right/refusal split count the 15 partial answers differently; nothing changed between the two.
- **Accuracy (independent checkers recompute from the CSVs without seeing the code).** Last full check of all 313: 213 right, 98 right refusals, 2 wrongly refused (Q002, Q299), 0 wrong. With those two now answered and checked: 215 right, 98 right refusals, 0 wrongly refused, 0 wrong.
- **Fresh check after the 30 Nov approvals review (this round).** 27 benchmark replies had changed since that full check, and none turned from an answer into a refusal or the reverse. All 27 were rechecked by a new blind checker: 18 right, 7 right refusals, 2 partly right, 0 wrong, 0 wrongly refused.
- **The 2 partly-right replies were fixed (wording only, in the readings layer):**
  - Q090 said the 26 June audit found the shelf empty "while the book showed 63". The store's count at 09:00 that day had already corrected the book to 0, two hours before the 11:00 audit. The reply now says the book showed 63 on 23 to 25 June, was corrected to 0 at 09:00 on 26 June, and the 11:00 audit found the shelf empty.
  - Q305 said "No record names a theft, but theft is not something these records could show. That is the best fit for the empty spell from 23 June." "That" read as if theft were the best fit. It now says the wrong product on the pallet is the best fit and that it does not explain the earlier spell.
- **These two fixes have not been rechecked by an independent checker.** I confirmed the new wording is printed in both replies, that every number in a reading appears in its reply (readings check: 53 readings, 0 failing), that 228 stored plans are re-stamped with none changed, and that all tests pass. A person or a fresh checker should read the two new sentences.
- **Lost sales:** Q002 and Q299 now answer with a labelled estimate (159 bags, ₹42,135 for 5 kg atta), within about 1.3% of the data generator's full-June key (157 bags); see item A.

## 3. Decisions only a person can make
**A. Lost sales of 5 kg atta (Q002, Q299, and the ballpark in Q280): now answered with a labelled estimate.**
- Vinayak asked why Q002 and Q299 were still refused. The first version of this note had compared a full-June estimate with one episode of the answer key. The key for all of June records 157 lost bags of 5 kg atta (episodes of 4, 6, 4, 71 and 72 bags) and 97.2 empty open hours; the estimate is 159 bags, within about 1.3%.
- Q002 and Q299 now answer from `missed_sales_at_normal_rate` and the new `missed_sales_value_at_normal_rate`: about 159 bags of 5 kg atta, ₹42,135 at list price; for all items about ₹50,482. Both say it is an estimate, not a record and not lost profit. Q299 says that the items other than 5 kg atta (most of the total is atta) rest only on long stretches with no sale and are weaker, and that shorter stretches are not counted.
- A blind checker recomputed every number. Round 1: Q002 correct, Q299 partly right (one total mixed well-supported and weaker items). After a wording fix and two disclosed method choices (the usual gap ignores zero-minute gaps; units are rounded before the price), round 2: both correct.
- This reverses the 30 Nov review's decision to keep the refusals. The reviewer's reasons still stand as cautions: do not limit the estimate to audit-confirmed stretches (a lone sale at 09:30 on 11 June splits the 10 to 13 June gap, so it would drop real empty hours), and scope any estimate to the dates asked.
- For the owner: confirm the assumption (the ordinary rate of sale in the long stretches) and the 20 times rule. The refusal text that said "question 2" is gone, because the two questions are no longer on the gap list.

**B. Rules chosen here.** Confirmed in the 30 Nov 2026 review (both thresholds fit Store 014's gaps and mis-picks): 20 times the usual gap (a rule of thumb for fast-moving staples) and the 7-day rule for matching warehouse and store corrections.

**C. Reviewing the replies themselves.** The checkers are not the owner of the store's numbers. Review decision of 30 Nov 2026: triage by risk instead of reviewing everything.
- 228 stored plans: 144 reviewed; 84 changed after the review. Accept those a blind checker cleared; a person reviews only those touching multi-table joins, refunds or date-range traps (`python3 refusal-bench/ontology/plan_cache.py review "<question>" "<name>"`).
- 67 learned entries: 14 reviewed; review only those added or edited in the fourth round or that rely on stand-ins. 53 readings: a person reads them before publishing (Q090 and Q305 are approved, so 51 remain).
- 139 metrics: 121 are "proposed here from the recorded columns (owner to confirm)"; 18 come from the ontology. Approve the plain count and sum ones as a separate tier; the owner signs off only those with business thresholds or stand-ins (for example no_sale_runs, missed_sales_at_normal_rate, notice_lines_vs_dc_corrections, reorder_point_fit).
- Gap list (questions the records cannot answer): tested only on the benchmark questions. Approved as is for Store 014; revisit when question families outside the schema are added.

**D. Outside this layer.** LinkedIn slips: fix on LinkedIn first, then sync to the site, starting with the factual ones (the Ontology intro's "16 blogs" and "16 KPIs", now 19 posts and 18 KPIs; the broken link in Ontology Part 4; the missing "written by AI" and Sources footer in Part 9) (list in the project doc `linkedin-sync-slips-2026-11-29`).

## 4. Limits to state plainly
- The benchmark is 313 questions plus 524 more in other sets. "Right" means right on those, as recomputed by Claude checkers, not by the store's owner.
- Date windows: June records run 1 to 28 June 2026 (28 days, not 30). The month-end refund review cutoff is 29 June 09:00, which separates 3 never-refunded extra charges from the 4 unrefunded at the cutoff.
- Q002 and Q299 are answered with an estimate, not a recorded figure. Every benchmark reply is answered correctly or refused correctly, as judged by Claude checkers.
- Wording fixes in the readings layer mean the system's replies match what checkers verified. The Q090 and Q305 fixes are approved; the other 51 readings are not yet reviewed by a person.

## 5. Where things are
- `refusal-bench/HUMAN-APPROVALS.md`: the short list of approvals.
- `refusal-bench/results/knowledge-fix-13/`: README, all checker verdicts (`check-313/`, `check-after-93/`), run files (`runs/y1-3`, `runs/z1-3`).
- `refusal-bench/knowledge-layer/`: learned entries, readings, gap list.
- `refusal-bench/ontology/metrics_def.py`: the metrics.
