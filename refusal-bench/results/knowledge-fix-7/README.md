# The 7 questions the knowledge layer wrongly refused (29 Nov 2026)

**Why.** The full check of all 313 replies (`../answer-by-meaning/check-313/`) found 14 wrongly refused. 7 came from the knowledge layer's own gap list: Q003, Q009, Q059, Q161, Q163, Q303, Q305. Vinayak decided the knowledge layer has to be accurate and asked for these 7 to be fixed.

**Checked against the records first.** `q003.txt` to `q305.txt` are SQL checks on the 21 CSV files in a scratch database, apart from the answer path:

- Q003: toned milk sold out on the evenings of 2 June (last sale 18:55) and 3 June (19:58); 8,649 sold in June. True demand is not recorded.
- Q009: no June bill had atta, oil and dal together; 1 bill did in 4 May to 28 June. Bills carry no shopper.
- Q059: three long stretches with no 5 kg sale, 91.9 trading hours in all; the 12 and 26 June audits inside them found the shelf empty. A proxy, not a measure.
- Q161: 756 bills had a declined or failed UPI attempt; all ended in an approved payment (370 UPI, 268 cash, 118 card). Every June bill has exactly one approved payment.
- Q163: 26 extra debits, each a till 'failed: no response' attempt the provider approved (41 seconds to 27 hours later); 24 bills, all paid again. Why the till got no response is not recorded.
- Q303: when the 5 kg pack sold 88 and 90 a week (8 to 14 and 22 to 28 June, against 217), the 1 kg pack did not rise. Evidence, not proof.
- Q305: from 10 to 13 June the book showed 55 to 56 packs and sales restarted before the next delivery, so the stock was in the store. After the 22 June delivery the warehouse found its 1 kg slot short 160 units and its 5 kg slot over 64, and the store's 26 June count found 0 packs of 5 kg against a book of 63 and 263 of 1 kg against 106: the evidence points to 1 kg cases sent as 5 kg. No cause is recorded.

**What changed.**

- The gap list (`src/data/store014-gaps.json`, shown on post 219): entry 9 removed (answerable); 14 and 44 now ask only the part the records cannot answer; 4 and 41 now say what the records do show; 3 gives its own reason instead of "Same reason" and "As above". 62 entries remain.
- `knowledge-layer/learned.json`: 7 learned entries. Each names the metrics that show what the records hold, the gap entry for what they do not, who decided, and whether a person has reviewed the reply (not yet). The 7 questions came off `gap-questions-in-benchmark.json`.
- Semantic layer: 5 general metrics (`no_sale_runs`, `units_by_week_by_product`, `bills_with_products_together`, `timeouts_the_provider_approved`, `stock_corrections_by_row`). `final_tender_after_upi_failure` now shows "none (gave up)" with 0 instead of leaving the row out.
- Answer path: learned entries are read before any stored plan, in `deterministic_answer.py` and `plan_cache.answer`, so clearing the plan cache does not undo them. The learned file is part of the logic fingerprint.
- Plan cache: the 7 superseded gap plans removed; 305 re-stamped unchanged; Q214 accepted again (its only change is the new zero row).

**Same answer every time.** `run-1.json`, `run-2.json` (another hash seed) and `shuffled-rows.json` are identical (hash b70e5ca30dd82d66). With the last day's 3,001 rows removed, `new-records-run-1.json` and `-2.json` are identical (7a8e26d87e255f50) and nothing is blocked. Against the previous run, 15 of 837 replies changed: these 7, the same 7 in the gap question set, and Q214.

**Still open.** `seven-replies.txt` holds the 7 new replies; a person has not reviewed them. Q003: whether to give an estimate of the sales lost in the sold-out hours is a person's decision, and it would apply to Q002 too. The rule for a long stretch (20 times the usual gap between sales) is also for a person to review.
