# Fix, clear the cache, rerun all 313 (29 Nov 2026, second round)

**Asked by Vinayak:** "Fix what needs to be fixed, clear the cache, rerun all 313 questions, update the post".

**Fixed first (checked against the records, then built in the layers).**
- Q194: already right (193 failed UPI attempts; 145 'failed' + 48 'failed: no response').
- Q101: `fresh_writeoff_pct` now counts expired write-offs only and shows damaged apart.
- Nine learned entries in `knowledge-layer/learned.json` (L08 to L16): Q114, Q142, Q155, Q092, Q205, Q212, Q206, Q249, Q280. Each shows what the records hold; what they do not hold is the gap entry or the entry's own text.
- New general metrics (semantic layer, 94 in all): `reorder_point_fit`, `units_by_hour`, `notice_lines_vs_dc_corrections` (rule chosen here: 7 days, for a person to review), `extra_debits_and_refunds`, `price_below_list`, `missed_sales_at_normal_rate` (an estimate: assumes the ordinary rate of sale in long stretches with no sale). `write_off_by_reason` can be set by product.
- Gap entry 1 corrected (2 of 8 audits of the 5 kg pack found it empty, not 3).
- Q280: the ballpark is given because Vinayak asked for it in the question; the same estimate is not given for Q002/Q003 (still his decision).

**Clear and rerun.** `cache-before-clear.json` holds the 297 plans before. Every stored plan removed; 196 questions that need a plan planned again by 6 Claude agents from the v4 instructions alone (`planning/`; 35 are 'cannot'); the code checker refused none. 117 questions need no plan (gap list 56, learned 16, meaning 8, resolver 36, scope check 1).

**Same answer every time.** `run-1.json`, `run-2.json` (different hash seeds), `shuffled-rows.json`: identical (hash c7556306ad969886). `new-records-run-1/2.json` (3,001 rows of 28 June removed): identical, 0 blocked.

**Check of all 313 replies** (`check-313/`, seven Claude agents recomputing from the CSVs, not seeing the system): 138 right, 61 partly, 4 wrong, 100 right refusals, 10 wrongly refused.
- Of the 18 wrong or wrongly refused in the first full check: 13 right, 5 partly, 0 still wrong.
- New errors from re-planning: 14 (10 wrongly refused: Q053, Q102, Q103, Q210, Q214, Q215, Q224, Q228, Q231, Q287; 4 wrong: Q144, Q154, Q202, Q209). 11 were right before the clear.
- Still partly: learned Q205, Q212, Q303 (premise 'and 21 June' not corrected; no conclusion drawn).
- 0 of 252 stored plans reviewed by a person; the 9 new learned replies are unreviewed.
