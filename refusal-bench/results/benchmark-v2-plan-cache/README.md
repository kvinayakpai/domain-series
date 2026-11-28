# All 313 questions through the plan-cache process (28 Nov 2026)

Process: normalise the question, look up its accepted plan, code runs it, code writes the reply. The model is not called at answer time.

## Run 2 (after the gap rule): `previous-run/`, `verification-of-44/`
- 63 of 63 questions on the knowledge layer's gap list refuse outright (plan `{"gap": n}`: the layer's reason and what would have to be recorded).
- Two runs, separate processes: identical. 232 answered, 81 refused.
- 44 new plans verified from the CSVs: 40 correct refusals, 1 correct answer, 3 wrongly refused (Q102, Q224, Q299).

## Run 3 (this one): Q102 and Q224 fixed, half the cache cleared at random, all 313 rerun
- **Fix:** two metrics added to the semantic layer (now 56): `book_vs_prev_close` (27 dates; 186 of 189 product rows differ) and `retry_gap_seconds` (declined 16.36 s over 663 bills; no response 30.0 s over 42). Each question is pinned to its metric in `plan-cache/metric-pins.json`; a person approves pins, the model never picks a metric. Q299 stays a refusal under the gap rule.
- **Clearing:** 156 of 313 plans removed with `random.Random(20261128).sample` (ids in `cleared-half.json`). 33 of them are on the gap list and 1 is pinned: answered with no model call. The other 122 were planned again by Claude agents from the v4 prompt only (no sight of old plans), then run from the cache.
- **Two runs after clearing** (`after-clearing-run-1/2.json`, separate processes): identical.
- **Kept half (157):** the same reply as before, word for word, 157 of 157.
- **Cleared half (156):** same decision 151 of 156; same reply word for word only 22. 5 flipped from answered to refused (Q021, Q146, Q244, Q263, Q290).
- **Changed figures:** of the cleared answers whose figures differ, many only report different columns. 31 had different numbers; with the 5 flips, 36 were checked against the CSVs (`verification-after-clearing/`).
  - New replies: 20 correct, 11 right but narrower than asked, 3 correct refusals (Q021, Q263, Q290), 2 wrongly refused (Q146, Q244), 0 wrong.
  - Old replies to the same 36: 23 correct, 12 narrower, 1 wrong (Q268).
  - Some verifiers read replies cut at 1,200 to 1,800 characters.
- **Reading:** the cache is what makes answers identical. A re-planned question keeps its decision 97% of the time, but wording and figures can change, and a few answers get worse (Q146, Q244 now refused though answerable).
- Not verified: the 97 cleared answers whose figures differ by my crude test only partly (53 of them are subsets of the old figures); only the 31 with different numbers and the 5 flips were checked.

## Q146 and Q244 restored
Both were wrongly refused after re-planning. Their earlier plans (verified correct) were put back as accepted plans, noted in each entry's `source`. Rerun twice (`after-clearing-run-3/4.json`): identical, 231 answered and 82 refused; both questions give their earlier answers word for word.

## Full clear (all 313 plans removed) and rerun
- 65 questions needed no model (63 on the gap list, 2 pinned). The other 248 were planned again by six Claude agents from the v4 prompt only. Two of the agents said they wrote their plans from one script after reading a single prompt in full, so those plans are less independent than the rest.
- Two runs from the rebuilt cache (`after-full-clear-run-1/2.json`): identical. 223 answered, 90 refused.
- Against the previous state (`after-clearing-run-3.json`): 61 replies word for word the same, 18 decision flips (12 answered to refused, 6 refused to answered), 53 with different figures, 152 whose figures sit inside the old ones, 11 where the old sit inside the new, and 18 refusals with different words.
- Checked from the CSVs (71: the flips and the different figures; `verification-after-full-clear/`):
  - New: 28 correct, 28 right but narrower, 4 correct refusals, 9 wrongly refused, 2 wrong.
  - Old (same 71): 34 correct, 32 narrower, 5 correct refusals, 0 wrongly refused, 0 wrong.
  - Wrong: Q273 (a question about Store 015 was answered with Store 014's 567 bags; the old plan refused it correctly) and Q057 (product returns are not recorded; the new plan gave unrelated UPI refunds).
  - Wrongly refused: Q053, Q146, Q147, Q214, Q216, Q222, Q223, Q244, Q275.
- Reading: the cache keeps answers identical, but a rebuilt cache is only as good as the plans a model writes on that day, and here it was worse than the one it replaced. The rebuilt cache is saved as `cache-after-full-clear.json`; the live `plan-cache/accepted-plans.json` was restored to the earlier verified one (`cache-before-full-clear.json`).
