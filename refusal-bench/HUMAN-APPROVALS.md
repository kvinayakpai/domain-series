# What only a person can approve (Store 014 conversational layer)

Everything else is done and checked: all 313 benchmark replies are right or right refusals (215 right, 98 right refusals, none wrongly refused), and three runs give one hash on all 837 replies. This file lists what is left, and each item needs a person's decision, not more engineering. Counts are from main after the 30 Nov 2026 review was applied. The 27 replies that the review changed were rechecked by a blind checker (18 right, 7 right refusals, 2 wording slips, since fixed), and the two lost-sales replies were checked and are right.

## 1. Lost sales (Q002, Q299, Q280): answered with a labelled estimate; a person confirms the assumption
- Q002 (5 kg atta) and Q299 (all items) now answer, as Q280 does, from the metrics `missed_sales_at_normal_rate` and `missed_sales_value_at_normal_rate`. Both say it is an estimate, not a record and not lost profit.
- The estimate for 5 kg atta is about 159 bags, ₹42,135 at list price. The data generator's answer key for all of June (not used by the system) says 157 bags, so they are about 1.3% apart. Q299 adds the other items, which rest only on long stretches with no sale; the reply says they are weaker.
- A blind checker rated both replies correct (after one wording fix). Replies are unreviewed by a person.
- Decide: confirm the assumption (shoppers came at the ordinary rate during the long stretches) and the 20 times rule; or change it. The 30 Nov review had kept Q002 and Q299 as refusals; this reverses that after Vinayak asked why they were still refused.

## 2. Rules chosen here
Both were approved by Vinayak in the 30 Nov 2026 review: 20 times the usual gap (a rule of thumb for fast-moving staples) and the 7-day rule.

## 3. Reviewing the replies themselves
Nothing below is wrong as far as the checkers could tell; a checker is not a person who owns the store's numbers.
- **228 stored plans**, 144 reviewed (their replies are word for word what Vinayak approved on 30 Nov 2026). The other 84 changed after his review. A person approves one with `python3 refusal-bench/ontology/plan_cache.py review "<question>" "<name>"`. A reviewed plan survives `plan_cache.py clear`.
- **67 learned entries** (`knowledge-layer/learned.json`), 14 reviewed; **53 readings** (`knowledge-layer/readings.json`), none reviewed.
- **121 metrics** (of 139) are "proposed here from the recorded columns (owner to confirm)" in the semantic layer; 18 come from the ontology.
- **The gap list** (questions the records cannot answer) was only tested on the benchmark questions. A person should read it for questions the benchmark does not cover.

## 4. Outside this layer
- LinkedIn slips: the site mirrors LinkedIn, so those edits start there (see `claude/linkedin-sync-slips-2026-11-29.md` in the project).
